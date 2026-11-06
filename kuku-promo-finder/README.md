# Promo Finder

Reads a microdrama's screenplays and finds the best 20-60 second promo clips: exact start and end
timestamps for every segment, the hook, the cliffhanger, one line on why it works, and a ranked
posting order.

## Run it

```bash
pip install -r requirements.txt

# 1. No API key: keyword baseline (fast, free, weaker)
python run.py --input path/to/show_folder_or.zip --model rules

# 2. With a free model (Google AI Studio key)
export GEMINI_API_KEY=...
python run.py --input path/to/show.zip --model gemini

# quick test on a few episodes
python run.py --input path/to/show.zip --model groq --episodes 1-5

# web app
streamlit run app.py
```

Outputs go to `outputs/<show>_<model>_<time>/`:
`promos_ranked.csv`, `promos_ranked.json`, `rejected_and_duplicates.json`, `run_log.json`.
Every model reply is also saved, unedited, in `.llm_cache/`.

## Swap the model

One flag: `--model gemini | groq | openrouter | openai | anthropic | ollama`.
To add a new model, add one line to `PRESETS` in `promo_finder/llm.py`.
`LLM_MODEL=<name>` overrides the model name within a provider. Nothing else changes.

## How it works

```
screenplay .txt
  -> parse (code)            every line becomes a numbered beat: E07-B034 [01:24.00-01:26.10]
  -> propose (LLM)           picks promos by BEAT ID only, never writes timestamps
  -> check (code)            20-60s? hook in first 3s? ends on cliffhanger? beat IDs real?
  -> repair (LLM, 1 round)   gets the checker's exact complaints and fixes them
  -> judge (LLM)             a separate "stranger who never saw the show" scores each clip
                             from the clip text alone (no logline, no context)
  -> stitch (LLM)            joins 2-3 strong clips, across episodes, into one promo
  -> auto-trim (code)        clips over 60s: keep the hook part and the cliffhanger part, cut the middle
  -> rank (code)             business score (see below), dedupe
  -> launch batch (code)     6 varied ads to post first + editor_brief.md
```

Cuts are snapped to real camera-shot boundaries and never land mid-line.

## Business logic (promo_finder/business.py)

Promos are paid user-acquisition ads, and every new show needs a varied batch on launch day.
So the tool ranks clips by a **business score**, not just drama:

| Signal | Weight | Why it matters for growth |
|---|---|---|
| Thumb-stop (hook score) | 0.35 | Drives 3-second view rate: the ad's first hurdle |
| Need-to-continue (cliffhanger score) | 0.35 | Drives click-through to the show |
| Standalone clarity | 0.15 | Cold audiences have zero context |
| Funnel fit | 0.15 | Promos from free episodes (assumed 1-10) pay off before the paywall |
| Spoiler risk | penalty | Giving away a twist removes a reason to watch |

Then it picks a **launch batch** of 6 ads: the best scores with variety rules (max 2 per story angle,
max 1 per episode), because ad tests need different angles, and single ads go stale fast.
Each run writes `editor_brief.md`: launch batch, backups, what needs a human check, and editor time
saved. Every assumption is in `CONFIG` and can be changed in one place.

## How we'd know it works once live

- Leading: editor approval rate of the launch batch, and minutes from script to approved batch.
- Ad metrics per promo: 3-second view rate (hook), completion rate, click-through, cost per install.
- Test: for a few shows, run tool picks and editor picks side by side in the same ad account.
- Feedback loop: approve/reject decisions and ad results become the data to re-tune the weights.

## Check quality

1. Hand-pick promos for a few episodes into `gold.csv` (see `gold_TEMPLATE.csv`).
2. `python evaluate.py gold.csv outputs/<run1> outputs/<run2>` gives recall, precision and
   hits in the top 5/10/20 for each run.
3. `python -m tests.test_llm_path <show_folder>` tests the LLM path offline with a fake model
   that makes typical mistakes (invented beat IDs, too-short clips, broken JSON).

## Deploy (Streamlit Community Cloud, free)

Push this repo to GitHub (the `.gitignore` keeps the screenplays and outputs out), go to
share.streamlit.io, pick the repo and `app.py`. Users paste their own API key in the sidebar,
or add one under the app's Secrets.

## Data

The input screenplays are confidential and are not in this repo.
