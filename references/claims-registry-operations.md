# Claims-Registry Operations

Use these mechanics when parallel scouting or adversarial checking produces claims that will feed a report.

## Aggregate parallel batches before checking

Give each concurrent scout separate `drafts/sources_<group>.jsonl` and `drafts/claims_<group>.jsonl` files instead of a shared registry; concurrent appenders can lose writes and invent incompatible record shapes. In the main context, aggregate deterministically before Round 3:

1. Normalize every record to the source and claim schemas.
2. Recompute `source_id` from the canonical locator and deduplicate sources by that locator.
3. Remap claims to sequential `C`-IDs while retaining the authored source linkage.
4. Set unchecked claims to `candidate`, then run `claims_check.py`.

Do not treat a scout's nonstandard `kind`, lifecycle label, or self-assigned confidence as validated evidence. Preserve useful scout caveats in the checker notes or claim locator rather than extending the schema ad hoc.

## Merge checker verdicts without losing evidence

Merge each checker result into a copy of its original claim by `claim_id`; never replace the original record with the checker's response. Checkers may return only lifecycle and `check` metadata, and a sparse merge silently strips `evidence_quote`, provenance, timestamps, and authorship. Normalize verdict aliases such as `supported` and `supported_with_caveat` to `confirmed`, map negative aliases to `refuted`, and supply the schema-required `checker` field when the checker omitted it.

Merge each checker wave as it lands, not in one whole-directory pass at the end — a re-run over already-merged verdict files trips the checked-twice guard and aborts, so merge per new wave (or per file) and track which check files are already consumed.

Run `claims_check.py` immediately after the merge and before rebuilding `evidence.jsonl` or assigning correction IDs. This catches partial records at the boundary where they are still cheap to repair, instead of failing during drafting or citation conversion.

## Batch checkers by source, not claim range

Group Round-3 checkers by SOURCE: each checker fetches each primary once and verifies
every claim for its 3-4 assigned sources (~50-65 claims per checker is a reliable
band; ten checkers cover a ~550-claim register). Checkers must verify evidence quotes
against the LIVE source, not only the on-disk artifact — that catches extraction
corruption the artifact-substring check cannot see. Register sources and their
sha-derived `source_id`s BEFORE dispatching Round 2 and pass the IDs in every brief,
so claims carry the final `source_id` from the start; retroactively remapping
scout-invented IDs loses provenance.

## Check the whole statement

Compare every clause with the source, not merely whether `evidence_quote` appears in it. A valid quote can support the first clause while the statement adds an unsupported cause, drops a qualifier, or expands the population. Reject or correct the entire claim accordingly.

Recheck every checker-generated replacement in a fresh context. Discard a replacement that repeats the original overreach; correction authorship does not make the correction self-validating. Bound the loop: once two independent checkers have confirmed the statement and evidence quote verbatim against the live source and only an optional metadata field (a `quote_locator` parenthetical) oscillates across successive corrections, stop dispatching agents — close the fixpoint with a documented mechanical verification (quote position under the stated heading, checked against the live text or a byte-identical capture) recorded in the claim's `check` record. A third agent round-trip over a locator parenthetical adds no rigor.

Verify delegated file writes by absolute path and readback before aggregation. A subagent's success report does not prove that a vault-relative note landed in the intended report directory; path resolution can place it at the vault root. Check each artifact's `source_url`, ingestion metadata, and body hash mechanically rather than trusting its manifest. Expect inconsistent artifact frontmatter across batches — agents write prose into `canonical_locator` and hash different body conventions (with or without the trailing separator) — so run a normalization pass that resets `canonical_locator` from `sources.jsonl` by `source_id` and recomputes every `sha256` over one canonical body (everything after the frontmatter delimiter), repairing frontmatter only and never extract content.

## Hand corrections to drafting briefs explicitly

When the register contains a corrected claim (a `superseded` original with a round-3 replacement), the drafting brief must name the replacement ID AND the specific error the correction removed. A source often prints the same shorthand a checker just corrected (a paper's casual "debited from the balance" can restate a pending-payment mechanism the correction had fixed), and a writer reading only the source will reintroduce the error in the report's own voice. At assembly, mechanically scan the concatenated draft for citations to `superseded` or `discarded` IDs — a writer citing the original instead of the replacement is a critical finding, and a red team catches it after the fact at far higher cost than the scan.

## Forum threads: fetch whole, attribute by poster

Discourse ignores naive `?page=` fetches — pull `/t/<topic-id>.json` and page by `post_ids` to read a whole thread, and extract from the cooked HTML. LaTeX lives in `math`-span alt text, and naive tag-stripping lets a `&lt;` inside a formula delete the text after it — re-verify quotes after extraction. Discourse quote-blocks reproduce another author's text inside a reply, so a string match can attach one poster's math to a different author: resolve every quote to the posting author (post number + username) before validating an attribution-bearing claim, and require R2 statements citing replies to name the reply author.

## arXiv papers

Register the version-free locator (`arxiv:<id>`) with the version actually read in `raw_url`; the abs page always shows the newest version, so a report checked against v2 while v3 exists must scope its citations to the version read, and the checker reports the live version list without re-reading the new version. HTML renderings duplicate equations (MathJax plus TeX sources) and mangle subscripts; for equation-heavy passages quote from the PDF text (`arxiv.org/pdf/<id>`) rather than re-typing from the HTML. A paper's internal date header can disagree with the arXiv submission record (conversion artifacts); cite the arXiv record date and record the discrepancy instead of choosing one silently.

## GitHub repositories

Verify quotes against the RAW file (`raw.githubusercontent.com/<org>/<repo>/<branch>/<path>`): the rendered GitHub page flattens markdown links and badges, so a quote that matches the rendered page can fail against the raw text the artifact should mirror. README badges are images with alt text — a rendered status word ("draft", "WIP") is not a string in the raw file, so scope status claims to the rendering that shows it and quote the line that carries it.

## JS-rendered official pages

Collapsed accordions are invisible to naive innerText scrapes — verify presence/absence claims against the rendered DOM, not the fetched HTML. Embedded i18n JSON can carry strings the page never renders; a raw-source keyword search then "finds" content that does not display, so absence claims must be checked against what renders. News sites may 429 plain fetches; browser rendering resolves it and the DOM text is the comparison basis.

## Sync registry metadata from artifacts after aggregation

After Round 2 returns, sync `sources.jsonl` authors/title/year from each artifact's frontmatter: the deep-read agents extracted that metadata from the live pages, so it is more authoritative than the scout's provisional entries. Keep the canonical locator and `source_id` untouched — only the descriptive fields update.

## Scope mechanics claims to the source's spec vintage

Fast-moving specs (EIPs, consensus specs) change mechanics across drafts, and papers describe different drafts than the current text. Scope every timing/mechanics claim to its source and vintage ("the current EIP sets the payload deadline at 6 s"; "the paper models a 4 s deadline"), and never flatten timelines across vintages into one narrative — present the current spec's numbers as current and older ones as design history. When two sources pin different spec commits behind "current" (a forum post vs an analysis repo), record both pins and say which one the report treats as authoritative. Status pages can also show lapsed milestones (a Last Call deadline already passed with the page unchanged): scope status claims with an access date — "Last Call, deadline X (passed as of <date>)" — and re-verify at packaging.

## Quote hygiene: source typos and whitespace serialization

A verbatim quote proves the source printed it, not that it is true — when a source's printed formula contradicts its own derivation (e.g. a reversed inequality), state the corrected conclusion in the claim and never reproduce the misprint in the report. When a quote's only mismatch against the artifact is whitespace serialization (literal `\n` vs newlines, re-wrapped list lines), confirm the whitespace-normalized match first, then repair the claim's `evidence_quote` to the artifact's exact byte sequence so later mechanical checks pass without normalization; never alter words this way — a word-level mismatch is a finding, not a formatting fix.

For protocol and security incidents, verify order-sensitive mechanics and arithmetic against the normative specification plus raw transaction, log, or event data when secondary accounts disagree. A source can list the same numeric range but omit the ordering that determines how many operations apply. Save raw verifier output under `artifacts/` so the conclusion can be reproduced without trusting the checker’s summary.
