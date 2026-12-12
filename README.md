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
├── app.py                   # Main Streamlit application entry point
├── requirements.txt         # Python dependencies
├── .streamlit/
│   └── secrets.toml.example # Template for local/Streamlit Cloud secrets
└── README.md
```

## Setup & Installation

### 1. Clone the Repository

```bash
git clone [https://github.com/beamhonor0911/KuKu_Fm.git](https://github.com/beamhonor0911/KuKu_Fm.git)
cd KuKu_Fm
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Secrets & Environment Variables

Create a `.streamlit/secrets.toml` file (or set environment variables) with your required API keys and app access credentials:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
GROQ_API_KEY = "your_groq_api_key_here"
APP_PASSWORD = "your_access_password_here"
```

> **Security Note:** Never commit `.streamlit/secrets.toml` or `.env` files containing live API keys or passwords to GitHub.

### 4. Run the Application

```bash
streamlit run app.py
```

## Deployment (Streamlit Cloud)

1. Push your code to GitHub (`beamhonor0911/KuKu_Fm`).
2. Connect the repository in **Streamlit Community Cloud** and set the main file path (e.g., `app.py`).
3. Add your API keys and configuration values under **App settings → Secrets**.
4. Deploy and verify the live app URL.

## Author

**Anshuman Sharma** — [GitHub (@beamhonor0911)](https://github.com/beamhonor0911)
