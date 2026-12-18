#!/usr/bin/env python3
"""SessionStart hook: if ./docs/zkit/<project>/ exists, print one line per project with the next zkit step. Silent otherwise."""
import glob, os, re
STEPS = [("concept", "concepting"), ("requirements", "requirements"), ("resource-math", "resource-math"), ("ux", "ux"), ("contracts", "contracts"),
         ("data", "data"), ("architecture", "architecture"), ("mechanics", "mechanics"), ("resilience", "resilience"), ("roadmap", "roadmap")]
for d in sorted(glob.glob("docs/zkit/*/")):
    state = {}
    validate_first = False
    for f, skill in STEPS:
        p = os.path.join(d, f + ".md")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as doc:
                header = doc.read(3000)
            m = re.search(r"Status:\*{0,2}\s*(agreed|draft)", header, re.I)
            state[f] = (m.group(1).lower() if m else "draft")
            if f == "concept" and state[f] == "agreed":
                verdict = header.split("\n## ", 1)[0]
                validate_first = bool(re.search(r"\bVerdict:\*{0,2}[ \t]*Validate first\b", verdict, re.I))
    dec = os.path.join(d, "decisions.md")   # ux is optional: a decision "ux: not applicable" counts as done
    if "ux" not in state and os.path.exists(dec):
        with open(dec, encoding="utf-8") as decisions:
            if re.search(r"D-\d+:\s*ux:\s*not applicable", decisions.read(), re.I):
                state["ux"] = "agreed"
    nxt = next(((f, s) for f, s in STEPS if state.get(f) != "agreed"), None)
    name = os.path.basename(d.rstrip("/"))
    if nxt:
        done = [k for k, v in state.items() if v == 'agreed']
        hint = " Concept verdict: Validate first. Explore assumptions with /zkit:think." if validate_first else ""
        print(f"zkit: project '{name}' - {len(done)}/{len(STEPS)} agreed: {', '.join(done) or 'none'}; next document: {nxt[1]}.{hint} Run /zkit:flow to continue.")
    else:
        print(f"zkit: project '{name}' - all steps agreed.")
