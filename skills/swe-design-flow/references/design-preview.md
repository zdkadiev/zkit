# Local interactive preview

Use the preview when a reader needs to follow an edge or a part from LikeC4 into the corresponding project record. The launcher uses Python 3, an installed LikeC4 CLI and Pandoc. The checked toolchain uses LikeC4 1.61.0, Pandoc 3.13 and Mermaid CLI 12.2.0. Explicit executable paths take precedence. By default, the launcher looks on PATH, then checks `~/.local/share/zkit/preview-tools/node_modules/.bin` for LikeC4 and Mermaid CLI. To render Mermaid ER, state and sequence diagrams as local SVGs, also provide an installed Mermaid CLI with its browser runtime. The launcher detects `mmdc` on PATH or accepts `--mmdc /path/to/mmdc`. Select a local Chromium executable with `PUPPETEER_EXECUTABLE_PATH` when needed. When it is unavailable, the preview keeps the Mermaid source blocks and reports that fallback.

```sh
python3 -B skills/swe-design-flow/scripts/design_preview.py docs/zkit/<project>
```

An early project with domain records and no B-n parts or X-n boundaries opens directly at `/docs/domain.md`. This path needs Pandoc and can render SVGs with Mermaid CLI without LikeC4. The preview refreshes the projections only in its temporary snapshot. After architecture or contracts are available the viewer links to the same domain document from the navigation bar.

For a toolchain installed in a project directory, pass its executable directly.

```sh
python3 -B skills/swe-design-flow/scripts/design_preview.py docs/zkit/<project> \
  --likec4 ./node_modules/.bin/likec4 --pandoc /opt/homebrew/bin/pandoc
```

Open the printed loopback URL after the build finishes. The default port is allocated by the OS. Pass `--port 8123` for a fixed URL. LikeC4 views use hash routes. A source link opens the rendered document at its original Markdown path and ID, such as `/docs/data.md#E-2`. Every rendered document also links to the search page, the inventory and interactive diagrams.

## Search page

Every rendered document's navigation links to `/search.html`. The page is an offline type-ahead over the snapshot's records and documents: type a record ID (`FR-1`, `B-2`, `S-3`, `MC-1`, `DR-1`, `D-4`), a word from a title, or a document name. The suggestion list shows matching records and documents as you type; `↑`/`↓` chooses a suggestion, `Tab` completes the ID or path, `Enter` opens it and `Esc` closes the list. Below the field, matching records appear in a linked table (ID, kind, title, document) and matching documents in a second table.

A record link opens its owning document at the record anchor. The snapshot already anchors the design documents (`architecture`, `contracts`, `data`, `mechanics`, `resource-math`, `domain`, and `decisions.md` entries); anchors for records defined in `requirements.md` (`FR`, `NFR`, `C`, `P`, `Q`), `ux.md` (`U`, `J`), `resilience.md` (`F`, `T`, `O`, `DR`, `RA`, `RL`), `roadmap.md` (`PH`, `G`, `EP`, `TK`) and `research/R-n-*.md` are added to the temporary snapshot only, so project sources are not modified. The page and its script are self-contained, make no network requests and declare a restrictive Content Security Policy.

The preview builds a snapshot of the stage documents, their referenced local Markdown, contract specs and models, including the older `high-level-design.md`. It adds record anchors in that snapshot and generates its own inventory and LikeC4 model. Referenced Python files are displayed as text. Files behind symlinks and hidden paths are omitted. The server binds only to IPv4 loopback. The build uses the locally installed tools.

Press Ctrl-C to stop the server and release its temporary files. Restart after editing project sources. Capacity figures come from the project's current resource-math report.
