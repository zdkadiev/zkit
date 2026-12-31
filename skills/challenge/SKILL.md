---
name: challenge
description: Stress-test the case for a project, requirement, design or decision. Use for «оспорь концепцию», «разнеси решение», «что здесь лишнее», or a simpler design preserving the same goals. Includes simplify mode. Open-ended discussion belongs to think and document consistency checks to stage review.
---

# Challenge

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

For a vision, challenge the assumed route from action to outcome. Follow explicit vision links when relevant. Compare the stated aspiration, the project’s contribution and evidence of progress. Keep the vision available even if a particular product fails.

Give the strongest defensible recommendation in the developer's language. A design that survives the challenge deserves an explicit defence. Default to read-only work in chat. Skip project creation, link refresh, automatic stage progression and edits to decisions. Save a report only on request.

## Pick the target

- `/zkit:challenge` with a project, stage, claim or ID examines whether its central choices are justified. For a single decision, follow the current record, alternatives, evidence and affected guarantees. If superseded, explain the change and challenge the active choice unless asked for history.
- `/zkit:challenge simplify` or a request for a smaller alternative starts with removal. Preserve the requested guarantees, identify the first failure and add back only the responsibility needed to fix it. Return a coherent smaller design or explain why the current one is already justified.
- A pasted proposal is enough. For a project, use its configured zkit folder (default `docs/zkit/<project>/`). Ask only when the target is materially ambiguous. For a whole concept, read it end to end and examine relevant decisions, domain records, requirements, estimates, research and checks. State material gaps in coverage.

## Establish a fair comparison

Explain the best reason for the current design. Identify who gains, what they want to achieve or experience, and what must remain true even when things go wrong. Separate current commitments, working assumptions, examples, validation scope and long-term ambitions. Distinguish the developer's latest direction in conversation from the written baseline. Cite the passage or ID and status supporting each consequential claim. Keep your own hypothetical implementations explicit.

Distinguish a required outcome from a chosen way to achieve it. If you question an accepted rule itself, show both the best option that respects it and the value or guarantee lost by reopening it. Name the affected decision. A smaller pilot cannot stand in for the product.

## Look for the assumption that changes the answer

Use only the relevant tests. Concentrate on the few findings that could change a decision.

- **Borrowed model.** Identify the source of the analogy and the problem the borrowed rule solved. Which constraints still hold, which disappeared, and which are new? Rebuild a rival from the goal without relying on the borrowed structure. Check whether it quietly recreates the same dependency elsewhere.
- **Changing conditions.** Vary a presumed constant such as latency, scale, available expertise or the cost of switching. Identify the condition under which the rule stops paying for itself. Preserve its underlying guarantee.
- **Value and participation.** Find a case where the metric improves while the intended result gets worse. If people value learning, authorship, judgment or participation, check which part of the process must remain theirs. Include the option to decline automation.
- **Interactions.** Combine individually reasonable choices in a concrete sequence. Trace time, authority, ownership and available evidence. Check for an existing exception, recovery path or planned test. Separate a demonstrated contradiction from a conditional failure and an unanswered policy question.
- **System effects.** Follow costs and control across teams, operators, users and time. Who can exit, switch providers or recover if a dependency disappears? Check who absorbs displaced work or harm when one participant's metric improves.
- **Economics.** Compare equivalent accepted outcomes over the same horizon. Include coordination, transition, interruption, rework, failures and recovery. Separate measured results and estimates, identify the payer and avoid double counting. State the break-even condition when supported. With missing data, give the decisive measurement rather than an invented threshold.

## Stress-test the alternative

For a new rule, abstraction or document, find the concrete decision, handoff or failure it improves. Check whether an existing source can answer the question without maintaining another copy. Volume alone cannot establish waste. Use the strongest credible simpler rival, including existing practice when appropriate. Replay the same ordinary case and a discriminating failure through both options under the same constraints. Specify what disappears, what remains, who now does the work, and the first observable divergence. Apply the same scrutiny to your preferred option. Retract weak objections. A shorter diagram alone proves little.

## Return a recommendation

Lead with the finding that matters most. For each material finding connect evidence, scenario, consequence, recommendation and the observation that would reverse it. Distinguish what to keep, simplify, validate or explicitly renegotiate. Use a short comparison when it makes trade-offs clearer. A focused question can have a short answer.

End with the cheapest fair comparison that could settle the dispute. Give a baseline, equal acceptance conditions, disqualifying failures and the next decision for either outcome or an inconclusive result. Credit existing validation plans and identify what your check adds. Leave experiments, further research and changes to the developer's choice. Do not silently turn a critique into a decision.

If the developer then asks for a protocol, pass the contested premise and strongest rival to `/zkit:experiment`. Hand questions about changing the rules to `/zkit:evolution`, and requested simulations or replays to `/zkit:simulation`. Keep any execution limits.

If asked to save, use the requested path or a fresh `checks/challenge/<date>-<topic>.md` in the identified project. Include the scope, sources, assumptions and unresolved questions. Preserve older reports. The owning step handles any later approved design change.
