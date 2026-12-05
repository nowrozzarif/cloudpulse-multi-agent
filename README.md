# CloudPulse SaaS Autonomous Multi-Agent Research Workflow

Automated competitive intelligence workflow for **CloudPulse SaaS** (Elena Rostova, Toronto, Canada) comparing competitor pricing and feature updates against internal CloudPulse pricing to generate a quality-reviewed Markdown executive brief.

## Workflow & Architecture
1. **Data Collection (`cloudpulse_tools.py`):** Parses competitor pricing HTML (`data/competitor_sample.html` or a URL) and loads CloudPulse internal pricing (`data/cloudpulse_internal.json`).
2. **Research & Strategy (`cloudpulse_workflow.py`):** Runs researcher and executive strategist steps via local Ollama (`llama3.2:3b` on `http://localhost:11434`).
3. **Quality Critic & Revision Loop:** Scores the draft brief from 1 to 10 and runs a revision pass if the score is below 8/10.
4. **Report Output & API (`reports/`, `api_server.py`):** Saves timestamped Markdown briefs to `reports/run_<timestamp>/` and exposes `/health` and `/run-brief` via FastAPI.

## Setup & Run Locally
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python cloudpulse_workflow.py