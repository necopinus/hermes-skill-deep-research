# Math Notation and Diagrams in Research Reports

Load this file when a report needs equations, formal notation, or flow/timeline
Diagrams. It encodes the user's notation policy for reports whose primary deliverable
is the Obsidian-rendered Markdown: **Obsidian LaTeX and Mermaid are the first
choices**, not plain prose, ASCII art, or screenshots.

## Notation ladder (in order)

1. Inline math `$...$` and block math `$$...$$` (Obsidian renders MathJax).
2. Mermaid fenced code blocks for flows, timelines, and state machines.
3. If either is insufficient for a specific construct, pick the least-divergent
   alternative that renders (e.g. a well-labeled table instead of an unrenderable
   diagram type) and note the substitution in the report's Methodology appendix.
4. Absolute worst case, on an explicit user decision only: discard the Markdown and
   build the report in LaTeX. This waives the Markdown-source-of-truth contract —
   record the waiver and the reason in the Methodology appendix. Never take this
   branch on your own judgment mid-run; ask.

## LaTeX within Obsidian's MathJax

- Stay inside core MathJax: `aligned` inside `$$` for multi-line derivations —
  Obsidian does not render the `align` environment; no `\begin{figure}` floats,
  no equation numbering, no exotic packages (`mathtools`, `tikz`, etc.).
- Put block math on its own lines with blank lines around the `$$` fences; inline
  `$...$` must not span a line break — Obsidian will not pair the delimiters.
- **Dollar-sign collision:** a `$` amount in prose ("raised \$5 million") makes Obsidian
  pair two dollar signs across the paragraph into bogus math. Write currency as
  "USD 5 million" or escape it (`\$`) anywhere math is also used. Sweep the finished
  draft for stray `$` pairs before lint.
- Math in Markdown tables renders unreliably in Obsidian — keep formulas in prose or
  block math, and put only values in table cells.

## Mermaid

- `sequenceDiagram` for protocol handshakes and slot timelines; `flowchart`/
  `stateDiagram-v2` for state machines. Keep node labels short — long labels blow up
  the rendered width and the PDF page.
- **Every number in a diagram or equation is a factual assertion**: deadline seconds,
  boost weights, committee sizes must trace to validated claims before the diagram is
  drawn. Diagrams inherit the claims pipeline; there is no "illustrative" timing.
- Pandoc→LaTeX does NOT render Mermaid fences — see the PDF section.

## PDF generation with math and diagrams

- Pandoc→LaTeX renders `$`/`$$` math natively; no conversion needed. Mermaid fences
  come out as literal code blocks — pre-render them for the PDF copy only:
  generate the PDF from a working copy where each ```mermaid fence is replaced by an
  `![](artifacts/diagram-<n>.png)` include. Leave the published Markdown's fences
  intact (Obsidian renders them).
- Verified render commands:
  - `curl -s -o diagram.svg --data-binary @diagram.mmd https://kroki.io/mermaid/svg`
    (swap `svg` for `png`); one HTTP POST, no local install.
  - Fallback when offline: `npx -y @mermaid-js/mermaid-cli -i diagram.mmd -o
    diagram.png` (runs without a global install; downloads a headless browser on
    first use, so prefer kroki when networked).
- Save the mermaid sources under `analysis/` (or `drafts/`) and the rendered images
  under `artifacts/` so diagrams are reproducible; note the render command in the
  Methodology appendix.
- After PDF generation, check a diagram page visually, not just the text layer —
  `verify_pdf_text.py` cannot see whether an image rendered.

## Deep-reading math-heavy sources

- HTML extraction of papers mangles display math. When pulling `evidence_quote`
  spans from math-heavy sources, choose plain-text-safe spans (a sentence with inline
  symbols, a table row, a stated numeric bound) that still support the claim — never
  reconstruct the equation yourself into the quote field.
- If a source's key result only exists as unextractable math, capture the prose
  statement of the result as the quote and flag the equation for re-derivation or a
  PDF-based re-read in the claim notes.
