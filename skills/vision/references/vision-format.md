# Writing and sharing a vision

Use one canonical Markdown source. A developer can keep it above projects in the configured zkit root, at a chosen path, or in a separately maintained document. Follow a path in the request first, then the project's zkit folder convention, then the default.

```text
docs/zkit/
  vision.md
  archive/concept.md
  workshops/concept.md
```

A new file is a draft unless its wording was explicitly approved. On revision read it first, keep earlier choices unless superseded and explain what changed. A new interpretation in one project does not silently revise a shared value. Leave decisions and project status alone. Avoid publishing private project details in a shared file.

## Example draft

> **Status:** draft

### What becomes possible

A neighbour can investigate the history of a street and decide how to tell its story. She can spend an afternoon listening to a former resident while someone else searches for maps. If learning to decipher a faded ledger is the point of her project, she can keep that work too.

### What gets in the way

The organiser reports that finding the right records takes most of the time. We still need the archivist's perspective. Residents decide which stories can be shared.

### Different paths

A searchable archive could shorten the search. Local workshops could pair newcomers with people who know the collection. A community might use either approach or both.

### Evidence and limits

Check whether a newcomer can pursue a question they previously abandoned. Ask what help they still need, what part they chose to do and how much work moved to the archivist. More public stories alongside fewer residents consenting to publication would be a warning. A successful visit says little about long-term access for the whole neighbourhood.

## Project references

For an explicit association, use a standalone Markdown quote in the header of each authorised `concept.md`, before its first section. Use a meaningful label and a relative Markdown path from the concept, or a stable HTTPS link for separate repositories. Encode spaces in paths as `%20`. Preserve the other metadata.

```markdown
> **Vision:** [Local history for everyone](../vision.md)
```

The Russian label `> **Видение:**` is also supported. When drafting the concept, explain its particular contribution and uncertainty in its summary. The archive might shorten search time, while the workshops might improve independent reading skills. Do not copy the vision into each project. On a link-only request, change just the requested references, preserving the existing verdict and scope.

Run `python3 <skill-dir>/scripts/vision_links.py docs/zkit` to see which concepts explicitly point to which source. Pass several roots to compare projects across repositories. The script reads direct project concept headers, ignores unrelated files and makes no edits or network calls. It checks relative local file existence, not anchors, content, approval or causal claims. HTTPS links are listed as external and remain unverified. The local design preview is scoped to one project. Read shared sources outside that folder in a Markdown viewer. A missing or malformed explicit target needs attention. Projects without links stay independent.
