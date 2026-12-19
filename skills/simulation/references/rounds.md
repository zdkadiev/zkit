# Independent decisions and local replay

Use `scripts/round.py` from the simulation skill with Python 3.9 or newer. It collects one simultaneous round, serially, in fresh sessions. Each job gets only a fixed simulation instruction and its own prompt. Put every visible fact and the response contract inside that prompt. Neither the question nor a previous reply is added automatically.

## Prepare a round

Write the plan in a private working directory when preparing an authorised run. For a plan-only request, show the proposal in chat. Here two technicians independently assess one event.

```json
{
  "question": "Can the next shift start with an unresolved calibration?",
  "choice": {"field": "decision", "values": ["START", "WAIT"]},
  "jobs": [
    {"id": "day", "prompt": "Day technician. Start only after calibration passes. Result pending. Return JSON with decision START or WAIT."},
    {"id": "night", "prompt": "Night technician. Start only after calibration passes. Result pending. Return JSON with decision START or WAIT."}
  ]
}
```

IDs must be unique. Omit `choice` for free-form JSON objects. The runner then checks JSON structure only. Validate required application fields separately. With `choice`, use distinct strings or distinct integers. Types must match exactly. JSON count keys are strings, individual choices retain their type. A rejection or abstention may be a valid choice. Missing replies never count as a vote. Do not mix different questions or denominators in a count.

```sh
python3 "$runner" plan plan.json
python3 "$runner" replay saved-run
```

Set `runner` to the absolute path of `scripts/round.py`. Both commands are local and read-only. Plan checks structure and lists job IDs. Read the actual prompts before sending them. Replay rechecks the saved inputs and outputs, including missing jobs. It cannot certify the origin of a supplied recording.

## Live OpenCode run

Only for an authorised model run, check `opencode models`, `opencode run --help` and the available session export format. Use the exact provider/model approved for this trial. If the requested snapshot cannot be verified in advance and substitution is not authorised, resolve this before spending. A provider ID alone cannot confirm the underlying revision.

```sh
python3 "$runner" run plan.json new-run --model "$model" --max-calls 2 --timeout 300
```

- The output directory must be new. The cap bounds CLI run attempts in this round. It does not bound tokens, provider charges, internal retries or a later round. Track the whole trial budget independently. The timeout in seconds applies per CLI invocation. A disconnected client may leave a running server session. Inspect the archived result before considering a retry.
- The adapter requests denied tool permissions, uses a temporary working directory, and checks session exports against the exact prompt, reply and provider/model. OpenCode can use ambient configuration, credentials and plugins even in a temporary directory. Only use a trusted installation configured for isolated text calls and approved, non-sensitive inputs. Prompts can be visible in process arguments and session history. No project attachments or automatic approvals.
- The adapter expects OpenCode JSON events and an exported session with a single user message and single final assistant response. A timeout, model mismatch, tool action, incompatible CLI or verification failure stops new calls. Keep the error and all unattempted jobs. No automatic retries. Record any recovered attempt separately. Invalid JSON or an out-of-set choice remains an observed invalid answer.
- Report an exit code of 1 as incomplete or invalid decisions. Exit code 2 means invalid inputs, inconsistent evidence or a filesystem failure. Success confirms collection or replay. Judge the hypothesis separately.

## Evidence and follow-up

`round.json` contains `plan` with the effective prompts and, for live runs, `model`, `max_calls` and `timeout`. Each `responses.jsonl` row has an `id`, a `prompt_sha256` for the effective prompt and `status` of `reply` or `error`. A reply includes final `text` and `reply_sha256`. Compute digests on the exact UTF-8 strings without an added newline. Live replies include `model`, `session_sha256`, `tokens` and `cost` where supplied. Keep usage categories separate. A reported zero need not mean zero economic cost.

To replay other recordings, convert a copy to the same shape. Use the original prompts and response strings. Omit the manifest model for fixtures or imports without session evidence. Never fabricate a missing response, session or model. Retain the source separately. Checksums help detect accidental mismatches. Someone able to edit both data and checksums could change them together.

For the next round, write a fresh plan from the allowed public transcript and each participant’s own state. Do not concatenate private replies or provider reasoning. Fork from the same observation when comparing policies. Keep the acceptance function, input cases, random seeds where used and the report beside the run. Use the recorded decisions to recompute outcomes locally. A vote count alone cannot establish consent, enactment, eligibility, or a successful handover.
