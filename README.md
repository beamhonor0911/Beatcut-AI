# KuKu FM Promo Finder

An LLM-powered Streamlit application built to extract, score, and rank promotional clips from audio/podcast content, featuring a human-in-the-loop review workflow and exportable results.

## Key Features

- **LLM-Driven Promo Extraction & Ranking:** Uses Large Language Models (including Gemini and Groq backends) to identify and rank high-potential promotional segments.
- **Human-in-the-Loop Review Grid:** Interactive table/grid view to inspect, filter, curate, and approve extracted promo candidates before export.
- **Data Export:** Export filtered, reviewed promo results for downstream editing or campaign workflows.
- **Access & Secret Management:** Supports password-gated access and loads API credentials securely via Streamlit Secrets or environment variables rather than hardcoding keys in source files.

## Tech Stack

- **Frontend / App Framework:** Streamlit
- **LLM Integrations:** Google Gemini API, Groq API
- **Language & Data Processing:** Python, Pandas / NumPy

## Project Structure

```text
KuKu_Fm/
├── app.py                  # Main Streamlit application entry point (update if named differently)
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── secrets.toml.example# Template for local/Streamlit Cloud secrets (do not commit real secrets)
└── README.md
