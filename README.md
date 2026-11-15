# Producer Hedge Database (WIP)

A public, point-in-time database of U.S. crude oil producers' hedge positions,
extracted from SEC 10-Q/10-K filings with AI-assisted parsing.

Status: pilot under construction.

## Layout
- `src/cqlhedge/` — download, extraction, validation code
- `scripts/` — one-off probes and pipeline entry points
- `prompts/` — the extraction prompt (hashed and recorded before the test set is opened)
- `gold/` — hand-labelled gold standard for measuring extraction accuracy
- `tests/` — point-in-time and validation assertions
- `data/` — local cache of raw filings (not committed; rebuilt by scripts)

## Setup
Set `SEC_USER_AGENT="Your Name your@email"` (SEC rejects requests without a contact),
either as an environment variable or in `.env.local`. LLM extraction also needs
`ANTHROPIC_API_KEY` there and `pip install anthropic`; raw responses are cached in
`data/llm_cache/`, and evaluation reads only that cache.
