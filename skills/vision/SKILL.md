---
name: vision
description: Articulate a desired future, why it matters, and how to recognise progress. Use for «сформулируй видение», «какой мир мы хотим создать», a shared vision across projects, or vision.md. Use think for open exploration, concepting for a product or build verdict, and challenge for criticism.
---

# Vision

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Start from the developer's picture of a future. Speak their language. A vision can motivate several products, community efforts or changes in practice. It can survive the failure of any of them. Work in chat by default, even with no repository or project.

## Find the change worth making

- Show an ordinary day in that future for one concrete person. What can they do, keep, learn or choose? What stands in the way today? Name whose perspective is missing. Label imagined scenes as illustrations.
- Separate a valued outcome from scale, activity and the mechanism proposed to deliver it. Imagine the product succeeds by its metrics while someone is worse off. Identify what the metric missed.
- When it helps uncover a value, compare two worlds with the same headline result but a difference in control, effort, distribution of benefit or participation. Preserve compatible choices such as doing part of the work personally and delegating the rest. Ask for a trade-off only when a specific situation makes both impossible.
- Consider conflicts between stakeholders. Who can choose, refuse, change their mind or contest an outcome? What valuable experience should remain possible even if automation can finish the job faster?
- Remove the named product. Describe another way the change might happen, or explain what remains unknown. For each proposed path, show the assumption that connects it to the desired outcome and an observation that would weaken it.
- Distinguish near evidence from long-term aspiration. State what a small observation could demonstrate and what it leaves unresolved. Avoid inventing targets, consensus, facts about the present or a causal link from a pilot to an entire society.

These are thinking aids. Choose the ones that make a difference to this request. Reuse earlier answers. Ask one question at a time only when the answer would change the vision. If the intent is clear, finish without a question.

## Return a draft

Lead with the desired change in the developer's voice. Preserve their vocabulary and the parts they want to do themselves. Keep a short request short. For a fuller draft, cover the present gap, values, possible paths, signs of progress and signs of harm. Distinguish what the developer expressed, what you inferred and what remains contested. Keep conflicting views visible. Leave architecture, requirements and release planning to their own steps.

For an existing project, follow explicit vision links in its concept header and compare the stated intent with the current concept and applicable decisions. Identify changes in direction since those documents were written. A disagreement is a point to discuss. Keep the written baseline intact. A nearby vision file alone does not establish a project's intent.

## Save and share only on request

- A discussion, preview, agreement or request for wording stays in chat. Skip file creation, automatic research, project setup, link refresh and stage transitions.
- On a save request, use the requested file or the identified existing source. For a new shared vision the default is `docs/zkit/vision.md`, alongside project directories under the configured zkit root. Use the [writing and linking guide](references/vision-format.md). Preserve unrelated material. If several sources could be edited, resolve the target first.
- A request to link named projects authorises their vision references. Do not edit other projects or the shared vision as a side effect. For a map of existing links, use `python3 <skill-dir>/scripts/vision_links.py <zkit-root> ...` on the selected roots. Report limitations of inaccessible sources.
- If the developer wants a product concept, hand off the intended change, bounds and hypotheses to `/zkit:concepting`. Use `/zkit:challenge` when asked to test the causal claim or proxy. Neither the vision nor its approval is a prerequisite for a project.
