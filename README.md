> [!note]
> Forked from [199-biotechnologies/claude-deep-research-skill](https://github.com/199-biotechnologies/claude-deep-research-skill) at commit [f2f2c0f](https://github.com/199-biotechnologies/claude-deep-research-skill/commit/f2f2c0fa4e7617ca84c86b63f4bb40f77a746933) on July 17th 2026, and rewritten for Hermes Agent.

# Deep Research Skill for Hermes

Enterprise-grade research engine for [Hermes Agent](https://github.com/NousResearch/hermes-agent).
Produces citation-backed reports with source credibility scoring, layered search
(local wiki -> Kagi -> Exa), and automated validation.

## Installation

```bash
# Clone into the Hermes skills directory
git clone https://github.com/necopinus/hermes-skill-deep-research.git ~/.hermes/skills/research/deep-research
```

No additional dependencies required for basic usage (Python 3.9+ stdlib only).

### Prerequisites (MCP servers)

The search ladder runs over MCP servers configured in the Hermes config:

| Server | Role | Setup |
|--------|------|-------|
| obsidian-grimoire | Local wiki, searched first | Obsidian MCP pointed at `~/workspace/grimoire` |
| kagi | Primary web search | Kagi MCP + API key |
| exa | Semantic/neural search | Exa MCP + API key |

Reports are written to the `~/workspace/research` Obsidian vault via the `obsidian-research`
MCP server. If that vault/server isn't configured, fall back to plain file writes
(the skill degrades gracefully, but the MCP route is the intended path).

### Vault sync (git)

The research vault syncs via git. After a report completes:

```bash
cd ~/workspace/research && git pull
git add "[Topic]_Research_[YYYYMMDD]/" && git commit -m "<message>" && git push
```

### Optional: WeasyPrint (PDF output)

```bash
pip install weasyprint   # user-level install
```

## Usage

```
deep research on the current state of quantum computing
```

```
deep research in ultradeep mode: compare PostgreSQL vs Supabase for our stack
```

## Research Modes

| Mode | Phases | Duration | Best For |
|------|--------|----------|----------|
| Quick | 3 | 2-5 min | Initial exploration |
| Standard | 7 | 5-15 min | Most research questions |
| Deep | 8 | 15-25 min | Complex topics, critical decisions |
| UltraDeep | 8+ | 25-50 min | Comprehensive reports, maximum rigor |

## Pipeline

Scope &rarr; Plan &rarr; **Retrieve** (search ladder + parallel subagents) &rarr; Triangulate &rarr; Outline Refinement &rarr; Synthesize &rarr; Critique (with loop-back) &rarr; Refine &rarr; Package

**Delegation-first:** phases 3-8 run in `delegate_task` subagents (retrieval processing,
triangulation, outline analysis, per-finding section drafting, persona critiques,
targeted refinements). The main context keeps only scope/plan, cross-section synthesis,
and final validation — this keeps the bulk of token spend in subagents.

Key features:
- **Step 0**: Retrieves current date before searches (prevents stale training-data year assumptions)
- **Search ladder**: local wiki (`~/workspace/grimoire`) &rarr; Kagi MCP &rarr; Exa MCP, with provenance tracing to original URLs
- **Parallel retrieval**: batched concurrent searches + `delegate_task` subagents returning structured evidence objects
- **Delegated synthesis**: per-finding section-drafting subagents write directly to the report via MCP; main context writes only the cross-cutting Synthesis section
- **First Finish Search**: Adaptive quality thresholds by mode
- **Critique loop-back**: Phase 6 can return to Phase 3 with delta-queries if critical gaps found
- **Mandatory adversarial review**: independent red team (3-axis audit) + multi-persona critiques, all modes, with fix → re-audit loop (up to 3 passes)
- **Disk-persisted citations**: `sources.jsonl` survives context compaction and continuation sessions

## Output

Reports saved to `~/workspace/research/[Topic]_Research_[Date]/`:
- Markdown (primary source of truth, written via the obsidian-research MCP)
- `bibliography.md` — standalone ingestion map for wiki integration
- `artifacts/` — source extracts with llm-wiki `raw/` frontmatter, drop-in ready for `~/workspace/grimoire/raw/articles/`
- `sources.jsonl` / `evidence.jsonl` / `claims.jsonl` / `run_manifest.json`
- HTML (McKinsey-style, optional) and PDF (WeasyPrint, optional) — never auto-opened

Delivery is in-chat (summary + path) plus `MEDIA:` attachment on messaging gateways
(Discord/Telegram receive the report as a native file upload).

Reports >18K words continue via `delegate_task` batches or a fresh Hermes session
with a `continuation_state.json` handoff (see `references/continuation.md`).

## Quality Standards

- 10+ sources, 3+ per major claim
- Executive summary 200-400 words
- Findings 600-2,000 words each, prose-first (>=80%)
- Full bibliography with URLs, no placeholders
- Automated validation: `validate_report.py` (9 checks) + `verify_citations.py` (DOI/URL/hallucination detection)
- PDF text-layer verification: `verify_pdf_text.py` (run-together words, space density, encoding) — mandatory before delivery when a PDF is generated
- Validation loop: validate &rarr; fix &rarr; retry (max 3 cycles)

## Search Tools

| Tool | Priority | Setup |
|------|----------|-------|
| obsidian-grimoire MCP | **First** — local wiki, always | MCP config |
| Kagi MCP | **Primary web search** | MCP config + API key |
| Exa MCP | **Semantic/gap-fill** | MCP config + API key |
| web_search | Last-resort fallback | None (built-in) |

## Architecture

```
deep-research/
├── SKILL.md                          # Skill entry point (lean)
├── references/
│   ├── methodology.md                # 8-phase pipeline details + search ladder
│   ├── report-assembly.md            # Progressive generation + output/sync contract
│   ├── quality-gates.md              # Validation standards
│   ├── html-generation.md            # McKinsey HTML conversion
│   ├── continuation.md               # Continuation protocol (delegate_task / fresh session)
│   └── weasyprint_guidelines.md      # PDF generation
├── templates/
│   ├── report_template.md            # Report structure template
│   └── mckinsey_report_template.html # HTML report template
├── schemas/
│   ├── source.schema.json            # sources.jsonl entry structure
│   ├── evidence.schema.json          # evidence.jsonl entry structure
│   ├── claim.schema.json             # claims.jsonl (claims register) entry structure
│   └── run_manifest.schema.json      # run_manifest.json structure
├── scripts/
│   ├── extract_office_text.py        # Provided Office/PDF -> source_material/ (heading-safe)
│   ├── validate_report.py            # 9-check structure validator
│   ├── verify_citations.py           # DOI/URL/hallucination checker (pre-conversion)
│   ├── resolve_citations.py          # Post-conversion body/registry/bibliography cross-check
│   ├── verify_pdf_text.py            # PDF text-layer checker (MarkItDown-friendly)
│   ├── claims_check.py               # Claims register structural validation
│   ├── claims_convert.py             # [Cn] -> [Sn] conversion + inline Bibliography
│   ├── source_evaluator.py           # Source credibility scoring
│   ├── citation_manager.py           # Citation tracking
│   ├── md_to_html.py                 # Markdown to HTML converter
│   ├── verify_html.py                # HTML verification
│   └── evidence_store.py             # Evidence persistence
└── tests/
    └── fixtures/                     # Test report fixtures
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 3.2-hermes | 2026-08-01 | Delegation-first pipeline (phases 3-8 delegated to subagents; main context keeps scope/plan/final validation); mandatory PDF text-layer verification (`verify_pdf_text.py`, MarkItDown-friendly); PDF always generated + attached in gateway sessions; `env PATH` pin for `ob sync` (Node ABI) |
| 3.1-hermes | 2026-07-17 | Hermes port: search ladder (grimoire -> Kagi -> Exa), obsidian-research MCP writes, ~/workspace/research output + ob sync, MEDIA: delivery, grimoire-ready artifacts, continuation via delegate_task/fresh session |
| 2.3.1 | 2026-03-19 | Template/validator harmonization, structured evidence, critique loop-back, multi-persona red teaming |
| 2.3 | 2026-03-19 | Contract harmonization, search-cli integration, dynamic year detection, disk-persisted citations, validation loops |
| 2.2 | 2025-11-05 | Auto-continuation system for unlimited length |
| 2.1 | 2025-11-05 | Progressive file assembly |
| 1.0 | 2025-11-04 | Initial release |

## License

MIT - modify as needed for your workflow.
