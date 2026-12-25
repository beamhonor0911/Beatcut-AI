# Beatcut-AI

Finds, validates, improves, and exports 20-to-60 second promo clips from microdrama screenplays. **The LLM picks beat IDs; deterministic Python code owns every timestamp.**

[![CI](https://github.com/beamhonor0911/Beatcut-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/beamhonor0911/Beatcut-AI/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Coverage](https://img.shields.io/badge/core%20coverage-72%25-success)
[![Live Demo](https://img.shields.io/badge/demo-Streamlit%20Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://kuku-promo-finder-eval.streamlit.app/)

> **No confidential data in this repo.** The public demo and test suite use *The Glass Ledger*, an invented 5-episode synthetic microdrama under `kuku-promo-finder/samples/synthetic_show/`. A cached run loads instantaneously with **zero API calls or secrets**.

---

## Live Demo

- **App:** https://kuku-promo-finder-eval.streamlit.app/
- **Instant preview:** Click **Load Sample Script Package** to load the pre-computed synthetic 5-episode run (0 API calls, no key required).
- **BYOK mode:** Paste your own Groq / Gemini / OpenAI / Anthropic / OpenRouter key to run on custom `.zip` screenplay uploads.

---

## Verified Results (Real Offline Runs Only)

| Check / Suite | Result | Source |
|---|---|---|
| Offline `pytest -m "not live"` | **25 passed** (8.1s, 0 network calls) | `tests/` |
| Core non-UI line coverage | **72%** (`1,813` stmts, `504` missed) | `pyproject.toml` (`omit = ui/**`) |
| `mypy --strict` on new core modules | **0 errors** across 16 strict modules | `.github/workflows/ci.yml` |
| Synthetic golden eval (30 cases, `FakeLLM` offline) | **96.7%** Layer 1 pass rate (`29/30`) | [`evals/reports/fake-baseline-2026-12-25.json`](kuku-promo-finder/evals/reports/fake-baseline-2026-12-25.json) |

> **Honest note on Layer 3 LLM-as-a-judge:** The `evals/golden/cases.jsonl` suite (12 strong, 12 weak, 6 adversarial) and pairwise judge harness are built and wired for regression gating (`compare` exits non-zero if mean drops `>0.3` or pass rate drops `>5 pts`). The single Layer 1 miss (`G-ADV-06`: semantically resolved ending inside a 40s clip) intentionally illustrates why deterministic checks cannot replace a semantic judge. **Live cross-family judge scores and 30-item human Spearman calibration labels are left unpopulated until run with real API keys and manual human labels** — no numbers are fabricated here.

---

## Architecture

```mermaid
flowchart LR
    U[Streamlit UI<br/>launcher app.py + auth/budget] --> R[run_pipeline]
    R --> P[1. Parse beats<br/>code]
    P --> S[2. Keyword score<br/>baseline floor]
    S --> PR[3. Propose<br/>LLM, beat IDs only]
    PR --> C{4. Rule check<br/>20-60s, hook, IDs}
    C -- fail --> RP[Repair<br/>LLM, max 1 round] --> C
    C -- pass --> J[5. Rank-judge<br/>LLM stranger viewer]
    J --> W{Weak?<br/>hook < 6 or resolved}
    W -- yes --> IM[6. Improve<br/>LLM] --> C
    W -- no --> AD[7. Ad copy<br/>launch batch only]
    AD --> X[Export<br/>JSON / CSV / Markdown]
    subgraph LLM Layer
        RT[LLMRouter: httpx + Retry-After + jitter<br/>token bucket + circuit breaker + DiskCache]
    end
    PR & RP & J & IM & AD -.-> RT
    E[Offline Eval<br/>30 synthetic cases + pairwise judge] -.-> R
```

### Strict Layering
- Only `src/promo_finder/ui/` imports `streamlit` (enforced via core-without-streamlit import check).
- Only `src/promo_finder/llm/` makes outbound provider requests.
- Prompts live as versioned markdown files in `src/promo_finder/prompts/templates/*.md`; cache keys include `prompt_version` (`sha256(provider, model, prompt_version, temperature, system, user)`).

---

## Design Decisions & Tradeoffs

1. **Beat IDs, never timestamps from LLMs:** LLMs hallucinate durations and cut mid-sentence. Selecting pre-indexed beat IDs (`E01-B001`) lets deterministic code snap cuts cleanly. *Cost:* requires a parser tailored to screenplay formatting.
2. **Separate ranking judge and offline eval judge:** `eval/judge.py` evaluates independently (cross-family, temperature 0, reasoning-before-score, swapped A/B pairwise order) to avoid self-grading and position bias. *Cost:* extra offline tokens when running live evals.
3. **Plain `httpx` + custom `LLMRouter` instead of LangChain/LlamaIndex:** The pipeline is 5 structured calls. Explicit retries, `Retry-After` handling, full jitter, per-provider token buckets, circuit breaking (3 failures → 60s open), and key redaction are ~350 lines of testable code with zero framework bloat.
4. **Schema validation + 1 repair round, never fallback on schema error:** `complete_structured()` validates against Pydantic v2 models (`ProposerOut`, `JudgeOut`, `ImprovedClip`, `AdCopy`) and sends exact validation errors back once. Provider fallback triggers only on transport/429/5xx failures, not malformed JSON.
5. **Keyword baseline kept as floor and fallback:** If all providers fail or the shared daily token budget runs out, the pipeline degrades gracefully to rules-based scoring instead of crashing.

---

## Reliability & Security

- **Secrets & redaction:** `pydantic-settings` (`SecretStr`), `.env.example` template, `structlog` JSON logger redacting `*key*`, `*token*`, `*password*`, `*secret*`, `*authorization*`, and provider error redaction.
- **Upload hardening (`ingest/safe_zip.py`):** Blocks zip-slip (`..` / absolute paths), symlinks, >200 entries, >25MB uncompressed zip bombs, disallowed extensions (only `.txt`, `.md`, `.json`, `.csv`), and caps episodes at 40k chars.
- **Abuse & cost guardrails:** Constant-time password gate (`ui/auth.py` with `hmac.compare_digest` + exponential backoff, BYOK bypass), thread-safe UTC `DailyBudget` (`pipeline/budget.py`), and `server.maxUploadSize = 10`.
- **Prompt injection defense:** Untrusted script text is stripped of control characters/tags, wrapped in `<script_data>...</script_data>`, constrained by Pydantic length/URL validators (`no_links`), and checked for verbatim 12+ word dialogue copies in ad copy.

---

## Run Locally

```bash
cd kuku-promo-finder
python -m pip install uv          # if uv is not installed
uv sync --python 3.11
cp .env.example .env              # optional: sample demo works without keys
uv run streamlit run app.py
```

Run tests and offline eval:
```bash
uv run pytest -m "not live"
uv run python -m promo_finder.eval run --suite evals/golden/cases.jsonl --judge fake --out evals/reports/latest.json
uv run python -m promo_finder.eval compare evals/baseline.json evals/reports/latest.json
```

---

### CLI Usage & Swapping Models

```bash
cd kuku-promo-finder

# 1. Free keyword baseline (no API key needed)
uv run python run.py --input samples/synthetic_show --model rules

# 2. Free Gemini key (Google AI Studio)
export GEMINI_API_KEY="your-key"
uv run python run.py --input path/to/show.zip --model gemini

# 3. Quick run on a subset of episodes
export GROQ_API_KEY="your-key"
uv run python run.py --input path/to/show.zip --model groq --episodes 1-5
```

CLI runs write `promos_ranked.csv`, `promos_ranked.json`, `rejected_and_duplicates.json`, `editor_brief.md`, and `run_log.json` to `outputs/<show>_<model>_<time>/` (git-ignored).

- **Swap provider:** `--model gemini | groq | openrouter | openai | ollama | custom`
- **Override model name:** set `LLM_MODEL=<name>` (or configure `PROVIDER_URLS` / `DEFAULT_MODEL_CHAIN` in `src/promo_finder/config.py`)

### Expected Screenplay Format

Drop a folder or `.zip` of episode `.txt` files matching this structure (see `samples/synthetic_show/E01.txt` for a complete example):

```text
EPISODE NUMBER: Episode 1
EPISODE LOGLINE: One-sentence episode summary.
CONTINUITY NOTES: Optional context.

SCENE 1 — INT. LOCATION — NIGHT

**SOUND FX:**
Start: (00:00.00) | End: (00:01.80)
A microphone shriek cuts through polite applause.

**MAYA (Calm, Sharp):**
Start: (00:04.20) | End: (00:09.10)
"Forty million dollars vanished from the pension fund Tuesday night."
```

### Check Quality Against Hand-Picked Labels (`gold.csv`)

1. Copy `kuku-promo-finder/gold_TEMPLATE.csv` to `gold.csv` and label promos for a few episodes.
2. Compare runs:
   ```bash
   uv run python evaluate.py gold.csv outputs/<run1> outputs/<run2>
   ```
   Reports recall, precision, and hits in the top 5 / 10 / 20 for each run.

### Deploy Your Own Copy (Streamlit Community Cloud)

1. Push/fork `Beatcut-AI` (`.gitignore` already blocks screenplays, `outputs/`, `.llm_cache/`, and secrets).
2. On [share.streamlit.io](https://share.streamlit.io), select:
   - **Repository:** `beamhonor0911/Beatcut-AI` (or your fork)
   - **Branch:** `main`
   - **Main file path:** `kuku-promo-finder/app.py`
   - **Python version:** `3.11`
3. Add `GROQ_API_KEY`, `GEMINI_API_KEY`, and `APP_PASSWORD` under **App settings → Secrets** (or leave blank to run in synthetic-sample + BYOK mode).

---

## Configuration (`src/promo_finder/config.py`)

| Env Var | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | `""` | Primary fast LLM provider |
| `GEMINI_API_KEY` | `""` | Secondary fallback / cross-family eval judge |
| `APP_PASSWORD` | `""` | Shared demo password gate |
| `DAILY_TOKEN_BUDGET` | `300000` | Process-wide UTC daily token cap on shared key |
| `MAX_RUNS_PER_SESSION` | `5` | Per-session run ceiling |
| `MAX_EPISODES_PER_RUN` | `10` | Per-run episode ceiling on shared key |
| `LOG_PROMPTS` | `false` | Never log prompt/reply text by default |

---

## Project Layout

```text
kuku-promo-finder/
├── app.py                        # 7-line Streamlit Cloud launcher
├── pyproject.toml / uv.lock      # Dependencies, ruff, mypy, pytest, coverage
├── requirements.txt              # Pinned runtime export (--no-emit-project)
├── samples/synthetic_show/       # Invented 5-episode public sample + cached_run.json
├── evals/                        # Golden JSONL (30 cases), rubrics, baseline report
├── scripts/check_api.py          # Provider connectivity probe
├── tests/                        # Offline unit + integration pytest suite
└── src/promo_finder/
    ├── config.py / logging.py    # pydantic-settings + structlog JSON redaction
    ├── domain/                   # Frozen RunResult models + Pydantic LLM schemas
    ├── ingest/                   # Beat parser, safe ZIP extractor, sanitizer
    ├── llm/                      # base, openai_compat, router, cache, ratelimit, fake
    ├── prompts/                  # Versioned markdown templates + registry
    ├── observability/            # StageTimer, RunMetrics, RunManifest
    ├── pipeline/                 # clips, stages, ranking, budget, 7-stage runner
    ├── eval/                     # Layer 1 checks, Layer 2 retrieval, Layer 3 judge
    ├── export/                   # JSON (round-trip), CSV, Markdown brief
    └── ui/                       # auth, state, components/ (CSS + split builders), app
```

---

## Limitations & Next Steps

- **Limitations:** Text-only English screenplays; no audio/visual prosody; `PRICES` table ships unpopulated (add current provider rates before quoting dollar costs); live LLM-as-a-judge + 30 human calibration labels are pending real API runs.
- **Next steps:** Populate `PRICES` from live provider pricing pages, run cross-family live eval (Groq generator + Gemini judge) with 30 human labels to report Spearman agreement, wire `ui/app.py` tabs directly onto `pipeline.runner.run_pipeline()` + `export/`, add audio waveform alignment, and test winners against real ad CTR / CPI.

---

## Author

**Anshumaan Sharma** — [GitHub (@beamhonor0911)](https://github.com/beamhonor0911)
