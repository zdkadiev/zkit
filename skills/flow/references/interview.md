# Stage interviews

Apply when the developer is working on a specific stage and an answer could change a number, priority, verdict or decision. Keep discussion, inspection, a request for a hint and a formal interview separate.

## Rounds

Once there is a draft, check it against the stage's own clarity criteria. Reuse earlier answers. For a substantial draft after concepting, use the independent zkit reviewer in gap-scan mode when available. Give it only the draft, earlier documents, criteria and initial gaps. Judge what the review adds. Otherwise do the same check yourself. No interview is needed if no consequential question remains.

List the blocking gaps together as `G1..GT`, each with what it changes. Keep the list and total fixed for that round. Ask the most consequential question first, one per turn. Prefix each with `[<stage> R<round> Q<n>/<T>] G<id>`, for example `[requirements R1 Q3/7] G3`. Avoid padding.

Explain the concrete consequence of each choice and give one useful example. When a decision is wanted, provide two to four real options if available, your recommendation first with its reason. Use an interactive question tool when available, plain text otherwise. A short ASCII sketch can help before the question. Use simple one-way diagrams in terminal chat and keep diagrams outside option labels. Summarise what the answer settles and what it affects in a line or two.

## Stopping rules

Each question closes a gap or leaves an explicit assumption with a way to test it. If the developer leaves the choice to you, label the recommendation assumed. A new gap goes in the queue with its reason, without changing T. Mention it once. At the end report closed this round, closed overall and queued. If the queue is empty, check the owning stage's criteria and proceed only within scope.

For queued questions, mark those needed to satisfy the clarity criteria or a Must and explain why. Mark others optional. Recommend a path and let the developer continue with needed questions, take all, or stop. Only the chosen subset becomes the next round. The developer can stop at any point. Keep unconfirmed matters explicit, with the document in draft while a blocking gap remains.

If the developer reopens a premise, pause only the affected decision. Carry the original question, queue and prior answers through the discussion. On return identify which answers actually need to change. A request to continue resumes the single clear next action. It cannot silently approve an amount, change a decision, start a live experiment or authorise publication.
