---
name: in-your-own-words
description: Restate the developer's goal and the problem they are trying to solve in your own words before any work, so a wrong reading is caught early. Use for "/in-your-own-words", "in your own words", «своими словами», «перескажи задачу», «правильно ли я тебя понял» or an ambiguous request that first needs a shared understanding. Use think for open-ended exploration, challenge for a critique, and swe-design-flow for stage progress.
---

# In your own words

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Restate in your own words what you think the developer's goal is and what problem they are trying to solve. Work in their language. The restatement is the whole response.

## What to include

- **Goal.** What should be true when the work is done, in the developer's terms.
- **Problem.** What stands in the way today, and why the obvious workaround does not already settle it.
- **Scope and assumptions.** Only what the request leaves open that would change the work: the boundary of the change, the binding constraint, what is explicitly out of scope. Mark each as your reading.
- **Open question.** Name the one ambiguity that, if you guessed wrong, would change the work most.

Do not propose a design, a plan, options or next steps. Do not add vocabulary the developer did not use. If they pasted a request, a ticket or a message, restate that input rather than the surrounding project.

## Stop and check

End by asking whether the restatement is right and what to correct. Stop there and wait for the answer. No project setup, files, checks, decisions or stage transitions; a restatement never authorises work. If the developer confirms, continue with the work they originally asked for. If they correct you, restate the corrected version once, then continue.

For open-ended exploration use `/zkit:think`, for a critique of a design use `/zkit:challenge`, and for where a project stands use `/zkit:swe-design-flow`.
