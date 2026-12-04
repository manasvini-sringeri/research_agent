# Research Agent 🔬

An AI-powered research assistant built with **Python Flask**, **Streamlit**, and **IBM WatsonX AI**.

---

## Features

| Feature | Description |
|---------|-------------|
| 🧪 Full Research Pipeline | Multi-source gathering + AI analysis + report generation |
| 📝 Summarization | 4 styles: concise, detailed, bullet, academic |
| ❓ Ask AI | Grounded Q&A with optional context |
| 💬 Multi-turn Chat | Conversational research assistant |
| 🔗 URL Analyzer | Extract & summarize any webpage |
| 📄 ArXiv Search | Academic paper discovery |
| 📖 Wikipedia | Encyclopedic knowledge lookup |
| 🌐 Web Search | Real-time DuckDuckGo search |

---

## Project Structure

```
ResearchAgent/
├── app.py               # Flask API backend
├── streamlit_app.py     # Streamlit frontend UI
├── watsonx_engine.py    # IBM WatsonX AI engine
├── research_tools.py    # Web/Wikipedia/ArXiv tools
├── config.py            # Configuration
├── requirements.txt     # Python dependencies
├── start.bat            # Windows startup script
├── start.sh             # Linux/macOS startup script
├── env_config.txt       # Environment variable reference
└── .streamlit/
    └── config.toml      # Streamlit theme & server config
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Flask API
```bash
python app.py
```
The API runs at: **http://localhost:5001**

### 3. Start the Streamlit UI (new terminal)
```bash
streamlit run streamlit_app.py
```
The UI opens at: **http://localhost:8501**

### Windows — One-Click Start
```
start.bat
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/models` | List WatsonX models |
| POST | `/api/research` | Full research pipeline |
| POST | `/api/search` | Search (web/wiki/arxiv) |
| POST | `/api/summarize` | Summarize text |
| POST | `/api/ask` | Ask a question |
| POST | `/api/analyze` | Analyze topic |
| POST | `/api/report` | Generate report |
| POST | `/api/extract-url` | Extract URL content |

---

## WatsonX Configuration

| Setting | Value |
|---------|-------|
| API URL | `https://us-south.ml.cloud.ibm.com` |
| Project ID | `0052baaa-0cc5-4de9-8076-3ea0c1c8e1e8` |
| Default Model | `ibm/granite-13b-instruct-v2` |

> To change credentials, edit `config.py` or set environment variables.

---

## Environment Variables

Copy `env_config.txt` to `.env` and adjust as needed:

```
WATSONX_API_KEY=your_key
WATSONX_PROJECT_ID=your_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
DEFAULT_MODEL=ibm/granite-13b-instruct-v2
FLASK_PORT=5001
STREAMLIT_PORT=8501
```

---

## Supported Models

- `ibm/granite-13b-instruct-v2` (default)
- `ibm/granite-20b-multilingual`
- `meta-llama/llama-3-70b-instruct`
- `mistralai/mixtral-8x7b-instruct-v01`
- `ibm/granite-3-8b-instruct`

---

*Built with ❤️ using IBM WatsonX AI*
