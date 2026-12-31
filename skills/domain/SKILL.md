---
name: domain
description: Model a subject independently of implementation. Use for a domain map, domain.md, «предметная область», «модель домена», concept identity, ownership, lifecycles or several views of the same rules. Can inspect or create a model before requirements or in an existing zkit project. For free discussion use think, for storage design use data.
---

# Domain

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Make a distinction visible that changes how someone understands or acts in the world. Start with a concrete case and follow the same participants, objects and obligations as events unfold. Work in the developer's language.

## Scope and intent

This is an independent skill. No other stage is a prerequisite. Use the named project or the single relevant one in the project's zkit folder (default `docs/zkit/<project>/`). Ask only when the choice affects the result. Inspect the relevant concept, active decisions, evidence and drafts, including any existing domain model. Keep a draft's status visible. A stale or superseded statement cannot settle a dispute.

For a question, a walkthrough or a preview, work in chat without writing or running mutating tools. For a request to create or revise the model, or a direct domain invocation on a named project without a narrower question, produce `domain.md`. Preserve existing IDs, unrelated sections and the project's chosen scope on revision. Do not silently import or overwrite a legacy appendix.

## Build the model

1. **Find a boundary.** State whose world we are modelling, the decision or ambiguity, and what is external. If the same word has different meanings in two contexts, name them separately and describe what crosses the boundary.
2. **Trace identity and change.** Establish what makes two instances the same, when each begins and ends, and what survives replacement, cancellation or loss. Include relevant roles, events, quantities and evidence. Separate ownership, responsibility, authority, payment and knowledge when they can vary independently. For a device this might mean distinguishing the physical sensor, its registration and a reported reading.
3. **Name the relationships.** Use verbs with direction, time, scope and cardinality where known. Distinguish the fact, the observer's evidence and what remains unknown. Derive only useful projections from these same relationships. Never maintain a parallel set of facts per diagram.
4. **Try to break it.** Replay a normal event and a hard case across projections. Show before, event, after, what stayed true and what an observer can establish. State the invariant and an observable violation. If the views disagree, identify the competing sources, time or scope and one case that separates them. Leave a genuine policy choice with the developer.
5. **Try to remove it.** For a proposed concept, replay the strongest case using existing concepts only. Identify the first distinction lost, or leave the proposal out. Keep guesses and open questions visible without making them requirements.

Ask one consequential question at a time when needed. Offer a specific check when evidence is missing and let the developer defer it. Respect requests to explore without deciding. Finish with the main distinction, the hardest case and any decision that would change the model.

## Write and verify

Use the [format and worked example](references/domain-template.md) when producing a document. Keep stable DM and DL identifiers. Credit each claim to evidence or state its uncertainty. Record adopted decisions in the existing decision workflow only when authorised. Do not promote a draft, add a stage, or edit neighbouring documents as a side effect.

From the plugin root, with the project directory as the argument:

```sh
python3 skills/domain/scripts/check_domain.py <project-dir> --update
python3 skills/domain/scripts/check_domain.py <project-dir>
```

The update publishes anchors and Mermaid views in `domain.md` only. Review the projected edges beside the event walkthrough. The checker verifies structure and freshness. Test the actual meaning against the sources, including unresolved conflicts and exceptional cases. To check IDs and backlinks across a project, use `skills/requirements/scripts/link_docs.py <project-dir> --check`. Omit `--check` only for an authorised project-wide link refresh.

## Hand off by meaning

- Requirements own observable commitments and acceptance tests. Suggest one missing test when the model exposes a gap.
- Data owns stored representations, retention, writers and storage. One domain concept can have several representations or none.
- Architecture owns implementation boundaries. Mechanics owns algorithms, precise transitions and retries. Domain events describe what happened and why it matters.
- Cite relevant DM or DL records when handing off. An open proposal remains open. Return to the regular flow only on request.
