---
name: experiment
description: Design a discriminating test of an assumption or analyse a trial for a decision. Use for «как проверить гипотезу», «спроектируй эксперимент», controlled comparisons or a requested local trial. Use challenge for criticism, evolution for changeability, simulation for simulated runs and research for existing evidence.
---

# Experiment

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Work in the developer's language. Start with the choice the evidence could change. A claim and a concrete situation are enough. Keep this optional and independent of stage progress. Default to a plan in chat. An experiment design, an authorised run, saving a report and changing a product are distinct requests.

## Frame the decision

- Reuse the relevant guarantees, prior checks and decisions. For a project read the current source, not just its summary. Separate a decision from a draft, and new intent from the written baseline. If the proposed alternative breaks an accepted rule, also include the closest variant that respects it. Label the rule change and the guarantee at risk.
- Try to falsify the premise in the question itself. Check which participants, powers, rules and structures your setup silently makes mandatory. If one is disputed, include an arm where it is genuinely absent. Inspect who can still make the decision or veto it. A renamed replacement may quietly retain the disputed power.
- For an adaptive system, allow the structure itself to change during a run. Use `/zkit:evolution` if the ability to change the rules is itself in question. Specify who may initiate, accept, decline and undo a change, what is observable at that moment and which commitments survive. Compare with strong fixed alternatives and a cheaper adjustment within the same structure. Include stable conditions, persistent shifts and reversals faster than the response. Charge for the transition, including the cost of deciding. Identify whether the adaptation rule itself is fixed or tested.
- Express the hypothesis as a prediction and give the strongest rival explanation. Isolate the smallest difference between the two that would change the decision. Include the current way of working. Split a bundled change into controls, for example better information with the same authority, then different authority with the same information.
- Find a case where the preferred metric improves while the intended outcome gets worse. Preserve rights and chosen participation. Define disqualifying failures separately from cost and speed. A manual example or a counterexample can be sufficient for a universal claim.

Before extending a design, ask which observation would most change what gets built. Reuse an existing measurement or accepted deferral where relevant. On a request for a short check, lead with one discriminating case, the observable difference and what each outcome would change. Do not turn a useful learning exercise into a product viability review.

## Design before observing

Specify the unit of comparison, inputs, eligibility, shared budget and clock including coordination, quality rubric and judge, observation window and stopping rule. Pair the same cases across variants. Vary the relevant environment or failure. Specify repetitions, order effects and missing data when they matter. State which outcomes favour keeping, changing or investigating, including inconclusive results. Avoid arbitrary thresholds. Identify the first measurement needed if the decision depends on an unknown cost.

Compare whole accepted outcomes. Retain the denominator, failed attempts, unresolved work, human effort and recovery costs even with no successes. Separate recurring benefit, one-time switching cost and harm. Explain when the change could pay back. Give a smaller honest check if a full trial is costly.

## Keep the evidence interpretable

- For a plan, return the protocol and the next decision. Stop there. For an authorised run, stay within the agreed scope and resources. Hand a requested simulation to `/zkit:simulation` with the decision, controls and approved limits. Use isolation for local trials. Keep live actions, external spending and access to private data within explicit authority. If a dependency is missing, leave that part untested.
- Record settings, inputs, reproduction command and raw paired outcomes for requested saved runs. Verify the comparison with a known case and a negative control. Report deviations and follow-up analyses separately. Distinguish observed behaviour, model output and assumed inputs. State which result the model guarantees by construction. Never infer real-world prevalence from synthetic cases.
- Lead with the decision the evidence supports, a concrete example and the limits. A failed trial, null result or uncertainty is useful. Leave further work to the developer's choice. Do not edit project decisions, advance stages or block further design.

On an explicit save request use the requested path or a fresh `checks/experiment/<date>-<topic>.md` under the identified project. Mark a protocol as planned until it runs. Link any existing evidence, distinguish later amendments and put new supporting files beside the report in a directory of the same stem. Preserve previous runs and leave project decisions to their owner.
