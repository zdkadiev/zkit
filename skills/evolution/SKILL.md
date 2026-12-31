---
name: evolution
description: Examine how a system can change its structure, authority, goals or own rules for change. Use for «как система эволюционирует», «что если правила больше нельзя изменить», succession, switching costs and adaptation under changing conditions. Use roadmap for delivery planning and resilience for restoring an existing service.
---

# Evolution

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Identify what needs to keep working through change and what could legitimately become different. Work in the developer’s language. A proposal or concrete incident is enough. Default to read-only discussion, independently of project stages. Answer a narrow question with a narrow analysis.

## Find who can change what

- Start from the intended outcome and the people affected. Separate the outcome, its proxy, the current mechanism and the authority to change each of them. A promise protecting someone’s participation may outlive the mechanism that delivers it.
- Read relevant agreements and evidence if available. Distinguish current commitments, draft rules, later intent and proposed alternatives. Follow explicit vision links. Do not silently decide which commitments are permanent.
- Trace a change from observation through proposal, consent, activation and possible reversal. Name who can see, decide, act, object and recover. Identify the source of each power. Distinguish personal willingness, collective approval, effective authority and actual execution.
- Repeat the question for the change procedure itself. Could the system replace it, lose the last person able to invoke it, or bind future participants permanently? Separate choosing to retain a freedom from giving the platform authority to enforce it.

## Exercise a transition

Use the smallest trace that could overturn the recommendation. Pick relevant cases rather than a fixed questionnaire.

- Compare staying put, adjusting a local rule and changing the structure. Include a variant without a presumed actor or central decision when its necessity is disputed. Trace communication, work allocation, permission and outstanding obligations separately. Identify hidden dependencies on a coordinator, shared information or evaluator.
- Show a stable period, a persistent shift and a reversal faster than the system can respond. State which signals were available at the time. Try two different realities producing the same observations. Check late corrections and effects already outside the system.
- Remove the participant, resource or interface needed to authorise the change. Can the remaining system act, revise its rules and legitimately carry old commitments forward? Test simultaneous loss, mistaken removal and return if they alter the result. A new group needs its own basis to inherit existing rights.
- Separate a temporary mandate, a permanent transfer and a change of identity. Check the boundary just before and at activation. Exercise one subsequent decision under the new authority, including what happens if the transfer is disputed.
- Account for the cost of deciding, migration, interruption, learning, recovery and exit over the same horizon as the benefit. Avoid double counting. Keep protected outcomes separate from tradeable costs. If prices or probabilities are unknown, give a break-even condition or the missing observation.

## Give the developer a choice

Lead with the most consequential reachable state and a concrete transition. Explain what can change today, what remains blocked, what would make the change worthwhile and what evidence would reverse your view. Distinguish a consequence built into a rule from observed behaviour. State whether only the work, the structure, or the procedure for changing it actually changed.

When useful, suggest one discriminating check via `/zkit:experiment` or a replay with `/zkit:simulation`. Preserve the option to defer and continue designing. Do not run agents, create projects, move the step counter or rewrite agreements on your own. For an explicit save request, use the requested path or a fresh `checks/evolution/<date>-<topic>.md` under the identified project. Include the sources, before and after states, transition, costs and unresolved authority. Preserve prior reports.
