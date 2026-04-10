# Smart Survey Validator

AI-powered semantic validation engine for GASTAT (General Authority for Statistics) field surveys. Detects logical inconsistencies in survey data that traditional rule-based systems miss, such as age–experience–education conflicts and occupation–qualification mismatches.

## Description

**Problem:** Manual and rule-based validation fails to catch semantic errors such as a 14-year-old with a Master's degree and 10 years of experience, or a neurosurgeon with only a high school diploma.

**Solution:** A real-time validation engine that uses an LLM (Llama-3.3 via Groq) with few-shot prompting to reason about age, education, occupation, and years of experience. It produces a 0–100 confidence score, enumerates conflicts, and suggests corrections that enumerators can apply immediately.

## Features

- **Semantic validation** of personal and professional survey fields (age, education, occupation, years of experience)
- **Weighted scoring** using a fixed rubric (fatal, mismatch, outlier deductions; consistency bonuses)
- **Real-time streaming** of audit explanations before structured results
- **Suggested fixes** with one-click apply to pre-fill corrected job titles
- **Audit dashboard** with total/valid/invalid counts, average score, and expandable history
- **Exportable report** as Markdown for offline review
- **Graceful fallback** on API or network errors with user-facing error messages

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.11+ |
| UI | Streamlit |
| LLM | Groq (Llama-3.3-70b-versatile) |
| Framework | LangChain (langchain-core, langchain-groq) |
| Schemas | Pydantic v2 |
| Env | python-dotenv |

## Project Structure

```
smart auditor/
├── app.py              # Streamlit entry point (Surveys, Dashboard, Report pages)
├── engine.py           # LangChain LCEL chains, structured output, streaming
├── models.py           # Pydantic schemas (SurveyData, AuditResponse)
├── prompts.py          # System prompt, few-shot examples, scoring rubric
├── requirements.txt    # Python dependencies
├── .env.example        # Template for env vars (copy to .env, never commit .env)
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/Yazeed-Jonsh/Smart-Survey-Validator.git
   cd Smart-Survey-Validator
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv/Scripts/activate    # Windows
   source .venv/bin/activate # Linux / macOS
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Ensure `.env` exists with a valid `GROQ_API_KEY` (see Configuration).
2. Run the Streamlit app:

   ```bash
   streamlit run app.py
   ```

3. Use the sidebar to navigate:
   - **Surveys** — Enter survey data and submit for validation.
   - **Dashboard** — View audit metrics and history.
   - **Report** — Download audit history as Markdown.

## Configuration / Environment Variables

1. Copy the example file: `cp .env.example .env` (or `copy .env.example .env` on Windows)
2. Edit `.env` and replace `your_groq_api_key_here` with your Groq API key
3. Never commit `.env` or any file containing real API keys

Obtain an API key from [Groq Console](https://console.groq.com/).

## Development Workflow

- **Linting:** Run your preferred linter (e.g. Ruff, Pylint) on `app.py`, `engine.py`, `models.py`, `prompts.py`.
- **Testing:** Use the "Faisal Al-Zahrani" test case (Age 14, Master's, Financial Analyst, 10 yrs exp) to verify fatal conflict detection and score 0/100.
- **Imports:** Use `langchain_core` for prompts; avoid `langchain.prompts`.
- **Structured output:** The engine uses `llm.with_structured_output(AuditResponse)` for reliable JSON responses.
- **Prompt escaping:** In `ChatPromptTemplate` strings, escape literal curly braces as `{{` and `}}`.

## 🌟 Team Members

- **Weam Abbas**
- **Yazeed AlOmari**
- **Norah Alotaibi**
- **Norah2khalid**



## 🖥️ Project Demo
![Streamlit App Screenshot](image/image-1.png)

![Streamlit App Screenshot](image/image.png)
> This is a screenshot of the main interface of the application built using Streamlit.# Smart-Survey-Validator1
