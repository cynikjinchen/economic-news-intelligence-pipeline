# Economic News Intelligence Pipeline

Chinese version: [README_CN.md](README_CN.md)

A configurable Python pipeline for collecting economic and financial news from multiple sources, normalizing metadata, filtering low-quality content, performing event-level deduplication, ranking stories by economic relevance and market impact, optionally generating Chinese summaries with an LLM, and exporting structured daily DOCX reports.

## Overview

This project started as a practical daily news automation tool and was gradually refactored into a clearer public portfolio project. The current implementation keeps the original operational focus while presenting the workflow as an end-to-end information pipeline:

News Sources
-> Collection
-> Normalization
-> Source Quality Control
-> Date Filtering
-> Quality Filtering
-> Event-level Deduplication
-> Economic Relevance Ranking
-> Major Headline Fallback
-> Optional LLM Summarization
-> DOCX Report

## Features

- Multi-source collection from RSS, HTML listing pages, RSS discovery pages, and search-based fallback feeds
- Publication-date normalization with target-timezone filtering
- Source quality classification driven by YAML configuration
- Economic-first filtering with explainable exclusion reasons
- Multi-layer event deduplication with diagnostics
- Explainable ranking with score breakdown fields
- Commodity, macro, trade, policy, technology, and major-headline prioritization
- Optional Chinese LLM summarization after final selection
- LLM output validation and fallback safeguards
- Daily DOCX report generation
- Source health and selection diagnostics for debugging and auditing
- Direct-link validation so final report links prefer publisher URLs over wrapper links when possible

## Architecture

```mermaid
flowchart LR
    A["RSS / HTML / Search Sources"]
    B["Collection"]
    C["Normalization"]
    D["Source Quality"]
    E["Date & Quality Filtering"]
    F["Event Deduplication"]
    G["Economic Ranking"]
    H["Major Headline Fallback"]
    I["Optional LLM Summary"]
    J["DOCX Report"]
    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

## Project Structure

```text
news_agent/
├── config.yaml               # runtime defaults, output paths, paid domains, API toggles
├── config/
│   ├── keywords.yaml         # keyword and taxonomy policy
│   ├── sources.yaml          # source inventory
│   ├── source_quality.yaml   # source tiers and denylist policy
│   └── thresholds.yaml       # similarity, quality, ranking, and selection thresholds
├── run_daily_news.py         # CLI entrypoint
├── src/
│   ├── collect.py            # collection orchestrator
│   ├── collect_dates.py      # publication-date parsing helpers
│   ├── collect_http.py       # HTTP fallback helpers
│   ├── dedupe.py             # multi-layer event deduplication
│   ├── links.py              # link validation and URL fallback repair
│   ├── pipeline_config.py    # merged repository configuration loader
│   ├── quality.py            # date and quality filtering
│   ├── rank.py               # scoring and final selection
│   ├── render_docx.py        # report generation
│   ├── source_quality.py     # source classification
│   ├── summary.py            # optional LLM summarization and validation
│   └── utils.py              # runtime and date/url utilities
└── tests/                    # synthetic regression tests
```

## Deduplication Strategy

The deduplication layer is designed as a generic, explainable sequence rather than a collection of one-off patches.

1. Exact / canonical URL duplicate
2. Normalized title duplicate
3. High title similarity
4. Event fingerprint match
5. Fuzzy event similarity based on title tokens, extracted entities, action tokens, and publication date

In practice, the pipeline annotates each story with:

- `normalized_title`
- `strong_entities`
- `action_tokens`
- `event_tokens`
- `event_fingerprint`

This makes it possible to produce diagnostics such as:

- why a story was kept
- why another story was dropped as a duplicate
- which dedupe layer triggered the decision

## Ranking Strategy

Ranking combines multiple signals instead of relying on a single keyword score:

- source quality and source weight
- economic relevance
- market impact
- trade / commodity relevance
- headline importance
- recency
- watchlist bonus
- quality score
- major-headline fallback priority

Penalties are also applied for:

- soft-news patterns
- stale content
- duplicate density
- obvious soft-news patterns

The pipeline stores score components on each selected item so the final result is auditable rather than opaque. In practice, economic and market stories are selected first, and important domestic or international headlines are used as structured fallback when a section needs additional coverage.

## Configuration

Policy is intentionally separated from logic.

- `config.yaml`: runtime defaults, output paths, paid-domain rules, API toggles
- `config/keywords.yaml`: keyword dictionaries for collection, quality filtering, and ranking
- `config/sources.yaml`: source inventory
- `config/source_quality.yaml`: source tiers, acceptable domains, and denylist rules
- `config/thresholds.yaml`: similarity thresholds, ranking penalties, bucket caps, and fallback thresholds

This separation makes it easier to adjust behavior without editing core pipeline code.

## Running

Install dependencies:

```bash
pip install -r requirements.txt
```

Create environment variables:

```bash
cp .env.example .env
```

Dry run:

```bash
python run_daily_news.py --dry-run
```

Manual date backfill:

```bash
python run_daily_news.py --date 2026-08-09 --dry-run
```

Source diagnostics:

```bash
python run_daily_news.py --check-sources --date 2026-08-09
python run_daily_news.py --probe-domestic-sources --date 2026-08-09
python run_daily_news.py --probe-international-sources --date 2026-08-09
```

## Explainable Diagnostics

The project intentionally keeps operational diagnostics instead of hiding them.

Examples include:

- source health check output
- target-date counts by source
- selected candidate counts
- dedupe reports
- exclusion reasons
- ranking score breakdown
- source quality labels
- summary validation results

This is a core portfolio feature: each stage is inspectable.

## LLM Summarization

LLM summarization is optional and disabled by default.

The core collection, filtering, deduplication, ranking, and report-selection pipeline does not depend on an LLM. If summarization is disabled, provider credentials are unavailable, a local model is not running, or generation fails validation, the pipeline falls back to `manual_required` and still completes the rest of the workflow.

Supported optional backends:

- `openai`: cloud API summarization
- `ollama`: local model summarization through a locally running Ollama service

The summarization layer runs only after final selection and includes validation such as:

- language ratio checks
- length checks
- mixed-language detection
- template / repetition detection
- regeneration fallback

Example environment configuration:

```bash
# OpenAI
ENABLE_LLM_SUMMARY=true
SUMMARY_PROVIDER=openai
OPENAI_API_KEY=...
SUMMARY_MODEL=gpt-4o-mini

# Ollama
ENABLE_LLM_SUMMARY=true
SUMMARY_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:7b-instruct
OLLAMA_API_BASE=http://localhost:11434/api/generate
```

## Example Output

The pipeline generates a structured daily DOCX report and JSON diagnostics in the output directory. Runtime artifacts are intentionally git-ignored so production or private material is not committed to the public repository by default.

## Known Limitations

- Event deduplication is currently lexical and entity based. Semantically identical stories with substantially different wording may occasionally survive deduplication.
- Some publishers expose unreliable timestamps or update timestamps instead of original publish timestamps.
- Search-based fallback results can have weaker metadata than first-party RSS feeds.
- HTML listing pages do not always expose robust article-level metadata.
- Wrapper links from search-based feeds cannot always be converted into direct publisher URLs.
- Local summarization backends such as Ollama require the user to run a separate local model service.

## Future Improvements

- embedding-based semantic event clustering
- multilingual sentence-embedding deduplication
- more robust article-content extraction
- cross-day event tracking
- learned source reliability scoring
- learned ranking models
- better wrapper-link unwrapping for search-based feeds

## Security And Privacy Notes

Before publishing to GitHub, do not commit:

- `.env`
- generated `output/` artifacts
- `logs/`
- private DOCX reports
- cached snapshots
- internal launchd files or machine-specific automation files if not needed
- any credentials or internal URLs

The repository includes `.env.example` and an expanded `.gitignore` to help keep public and private material separated.
