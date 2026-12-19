"""Offline and live round contracts. The suite never contacts a provider."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/simulation/scripts/round.py"
SPEC = importlib.util.spec_from_file_location("simulation_round", SCRIPT)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)
MODEL = "provider/test-model"


def reply(job, text):
    return {"id": job["id"], "prompt_sha256": runner.digest(job["prompt"]),
            "status": "reply", "text": text, "reply_sha256": runner.digest(text)}


def events(sid, text):
    parts = [("step_start", {}), ("reasoning", {"text": "private trace"}),
             ("text", {"text": text}), ("step_finish", {"reason": "stop", "tokens": {"output": 6}})]
    return "\n".join(json.dumps({"sessionID": sid, "type": t, "part": p}) for t, p in parts)


def session(prompt, text):
    return {"messages": [
        {"type": "user", "text": prompt},
        {"type": "assistant", "model": {"providerID": "provider", "id": "test-model"},
         "finish": "stop", "content": [{"type": "reasoning", "text": "private trace"},
                                       {"type": "text", "text": text}]},
    ]}


class RoundTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "trial"
        self.plan = {"question": "Can the shift start?",
                     "jobs": [{"id": a, "prompt": "Only for " + a} for a in ("day", "night")],
                     "choice": {"field": "decision", "values": ["START", "WAIT"]}}
        self.input = self.root / "plan.json"
        self.input.write_text(json.dumps(self.plan))
        self.start = '{"decision":"START"}'
        self.wait = '{"decision":"WAIT"}'
        self.rows = [reply(j, v) for j, v in zip(self.plan["jobs"], (self.start, self.wait))]

    def cli(self, *args, expected=0):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=self.root,
                                env={"PATH": ""}, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        return json.loads(result.stdout) if result.stdout else None

    def save(self, rows):
        self.folder.mkdir()
        (self.folder / "round.json").write_text(json.dumps({"plan": self.plan}))
        (self.folder / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))

    def test_plan_and_replay_are_read_only_without_opencode(self):
        self.save(self.rows[::-1])

        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        self.assertEqual(self.cli("plan", self.input)["ids"], ["day", "night"])
        result = self.cli("replay", self.folder)
        self.assertEqual([r["choice"] for r in result["outcomes"]], ["START", "WAIT"])
        self.assertEqual(result["counts"], {"WAIT": 1, "START": 1})
        self.assertIsNone(result["model"])
        self.assertEqual(before, snapshot())

    def test_missing_is_neither_acceptance_nor_refusal(self):
        self.save(self.rows[:1])
        result = self.cli("replay", self.folder, expected=1)
        self.assertEqual(result["planned"], 2)
        self.assertEqual(result["counts"], {"START": 1, "WAIT": 0})
        self.assertEqual(result["status"], {"ok": 1, "missing": 1, "invalid": 0, "error": 0})

    def test_duplicate_or_unknown_response_cannot_fill_a_slot(self):
        for bad in (self.rows[0], dict(self.rows[1], id="other"),
                    dict(self.rows[1], text=self.start), dict(self.rows[1], prompt_sha256="changed")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                runner.summarize(self.plan, [self.rows[0], bad])

    def test_bad_plan_fails_before_any_call(self):
        with patch.object(runner, "ask") as ask:
            with self.assertRaises(ValueError):
                runner.validate(dict(self.plan, jobs=self.plan["jobs"] * 2))
            with self.assertRaises(ValueError):
                runner.validate(dict(self.plan, choice={"field": "vote", "values": [1, "1"]}))
            with self.assertRaises(ValueError):
                runner.collect(self.plan, self.folder, MODEL, 1, 10)
            self.assertFalse(self.folder.exists())
            self.save(self.rows)
            with self.assertRaises(FileExistsError):
                runner.collect(self.plan, self.folder, MODEL, 2, 10)
            ask.assert_not_called()

    def test_ambiguous_decisions_are_not_counted(self):
        for text in ('{"decision":"WAIT","decision":"START"}', 'not json', '["START"]',
                     '{"decision":"start"}', '{"decision":"START","other":NaN}'):
            with self.subTest(text=text):
                self.assertEqual(runner.decision(text, self.plan["choice"]), ("invalid", None))
        self.assertEqual(runner.decision('{"note":"open"}', None), ("ok", None))

    def test_categorical_choices_keep_types_and_zero(self):
        rule = {"field": "vote", "values": [0, 1]}
        for v in ("1", True, False, 1.0, None):
            with self.subTest(value=v):
                self.assertEqual(runner.decision(json.dumps({"vote": v}), rule), ("invalid", None))
        self.plan["choice"] = rule
        rows = [reply(job, '{"vote":0}') for job in self.plan["jobs"]]
        self.assertEqual(runner.summarize(self.plan, rows)["counts"], {0: 2, 1: 0})

    def test_collect_separate_prompts_verify_export_and_replay(self):
        runs = []
        calls = []

        def cli(args, directory, timeout):
            calls.append(args[0])
            self.assertEqual(list(Path(directory).iterdir()), [])
            if args[0] == "run":
                self.assertIn("--archived", args)
                self.assertNotIn("--auto", args)
                self.assertEqual(args[args.index("--model") + 1], MODEL)
                runs.append((directory, args[-1]))
                return events("sid-" + str(len(runs)), self.wait)
            self.assertEqual(args, ["session", "export", "sid-" + str(len(runs))])
            return json.dumps(session(runs[-1][1], self.wait))

        with patch.object(runner, "execute", side_effect=cli):
            result = runner.collect(self.plan, self.folder, MODEL, 2, 60)
        self.assertEqual(calls, ["run", "session", "run", "session"])
        self.assertNotEqual(runs[0][0], runs[1][0])
        self.assertEqual([r[1] for r in runs], [runner.PREFIX + j["prompt"] for j in self.plan["jobs"]])
        self.assertEqual(result["counts"]["WAIT"], 2)
        self.assertEqual(self.cli("replay", self.folder), result)
        log = (self.folder / "responses.jsonl").read_text()
        self.assertNotIn("private trace", log)
        self.assertNotIn("sid-1", log)
        self.assertEqual([json.loads(r)["tokens"]["output"] for r in log.splitlines()], [6, 6])

    def test_model_drift_stops_before_next_call(self):
        exp = session(runner.PREFIX + self.plan["jobs"][0]["prompt"], self.wait)
        exp["messages"][1]["model"]["id"] = "test-model-fast"
        with patch.object(runner, "execute", side_effect=[events("s", self.wait), json.dumps(exp)]) as cli:
            result = runner.collect(self.plan, self.folder, MODEL, 2, 60)
        self.assertEqual(cli.call_count, 2)
        self.assertEqual(result["status"], {"ok": 0, "missing": 1, "invalid": 0, "error": 1})
        self.assertEqual(self.cli("replay", self.folder, expected=1), result)

    def test_reject_mixed_sessions_unexpected_tools_and_ambiguous_exports(self):
        stream = events("s", self.wait)
        for bad in [stream.replace('"s"', '"other"', 1), stream.replace('"reasoning"', '"tool_use"'),
                    stream.replace('"stop"', '"length"')]:
            replies = [bad, json.dumps(session("p", self.wait))]
            with self.subTest(stream=bad), patch.object(runner, "execute", side_effect=replies) as cli:
                with self.assertRaises(runner.SessionError):
                    runner.ask("p", MODEL, self.root, 10)
                self.assertEqual(cli.call_count, 1)
        for exp in [session("wrong", self.wait), session("p", self.start)]:
            with self.assertRaises(ValueError):
                runner.verify_session(exp, MODEL, "p", self.wait)
        exp = session("p", self.wait)
        exp["messages"][1]["content"].append({"type": "tool"})
        with self.assertRaises(ValueError):
            runner.verify_session(exp, MODEL, "p", self.wait)

    def test_session_reuse_is_detected(self):
        rows = [dict(r, model=MODEL, session_sha256=runner.digest("same")) for r in self.rows]
        with self.assertRaises(ValueError):
            runner.summarize(self.plan, rows, MODEL)

    def test_invalid_is_distinct_from_missing_and_error(self):
        self.save([self.rows[0], reply(self.plan["jobs"][1], "I decline")])
        result = self.cli("replay", self.folder, expected=1)
        self.assertEqual(result["status"], {"ok": 1, "invalid": 1, "error": 0, "missing": 0})
        self.assertEqual(result["counts"], {"START": 1, "WAIT": 0})

    def test_live_cli_denies_automatic_approval(self):
        with patch.object(runner.subprocess, "run") as process:
            runner.execute(["run", "--model", MODEL], self.root, 8)
        args, kwargs = process.call_args
        self.assertNotIn("--auto", args[0])
        self.assertEqual(json.loads(kwargs["env"]["OPENCODE_PERMISSION"]), {"*": "deny"})
        self.assertEqual(kwargs["timeout"], 8)
        self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
        self.assertEqual(kwargs["cwd"], self.root)

    def test_timeout_keeps_completed_decision_and_never_retries(self):
        first = session(runner.PREFIX + self.plan["jobs"][0]["prompt"], self.start)
        calls = [events("s", self.start), json.dumps(first), subprocess.TimeoutExpired("private", 2)]
        with patch.object(runner, "execute", side_effect=calls) as cli:
            result = runner.collect(self.plan, self.folder, MODEL, 2, 2)
        self.assertEqual(cli.call_count, 3)
        self.assertEqual(result["counts"]["START"], 1)
        self.assertEqual(result["status"]["error"], 1)
        self.assertEqual(runner.replay(self.folder), result)
        self.assertNotIn("private", (self.folder / "responses.jsonl").read_text())


if __name__ == "__main__":
    unittest.main()
