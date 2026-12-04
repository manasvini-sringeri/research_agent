"""
Flask Backend API — Research Agent
Endpoints:
  POST /api/research       - Full research pipeline
  POST /api/summarize      - Summarize text
  POST /api/ask            - Ask a question
  POST /api/analyze        - Analyze topic from sources
  POST /api/report         - Generate research report
  POST /api/extract-url    - Extract URL content
  GET  /api/models         - List available WatsonX models
  GET  /api/health         - Health check
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback

from config import Config
from watsonx_engine import WatsonXEngine
from research_tools import (
    web_search,
    wikipedia_search,
    arxiv_search,
    extract_url_content,
    research_fetch,
)

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
CORS(app)

# Instantiate WatsonX engine once
engine = WatsonXEngine()


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------
def success(data: dict, status: int = 200):
    return jsonify({"status": "success", **data}), status


def error(message: str, status: int = 500):
    return jsonify({"status": "error", "message": message}), status


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.route("/api/health", methods=["GET"])
def health():
    return success({"message": "Research Agent API is running", "version": "1.0.0"})


# ---------------------------------------------------------------------------
# List available WatsonX models
# ---------------------------------------------------------------------------
@app.route("/api/models", methods=["GET"])
def list_models():
    try:
        models = engine.list_available_models()
        return success({"models": models, "count": len(models)})
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Web / Wikipedia / ArXiv search
# ---------------------------------------------------------------------------
@app.route("/api/search", methods=["POST"])
def search():
    data = request.get_json(force=True)
    query = data.get("query", "").strip()
    source = data.get("source", "web")  # web | wikipedia | arxiv | all
    max_results = int(data.get("max_results", Config.MAX_SEARCH_RESULTS))

    if not query:
        return error("query is required", 400)

    try:
        if source == "web":
            results = {"web": web_search(query, max_results)}
        elif source == "wikipedia":
            results = {"wikipedia": wikipedia_search(query)}
        elif source == "arxiv":
            results = {"arxiv": arxiv_search(query, max_results)}
        else:
            results = research_fetch(query)
        return success({"query": query, "source": source, "results": results})
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Full research pipeline
# ---------------------------------------------------------------------------
@app.route("/api/research", methods=["POST"])
def research():
    data = request.get_json(force=True)
    topic = data.get("topic", "").strip()
    model_id = data.get("model_id", Config.DEFAULT_MODEL)
    include_web = data.get("include_web", True)
    include_wiki = data.get("include_wiki", True)
    include_arxiv = data.get("include_arxiv", True)

    if not topic:
        return error("topic is required", 400)

    try:
        # 1. Gather sources
        sources = []
        fetch_data = {}

        if include_web:
            web_results = web_search(topic)
            fetch_data["web"] = web_results
            for r in web_results:
                sources.append({"title": r["title"], "content": r["snippet"], "url": r["url"]})

        if include_wiki:
            wiki = wikipedia_search(topic)
            fetch_data["wikipedia"] = wiki
            if wiki.get("summary"):
                sources.append({"title": wiki["title"], "content": wiki["summary"], "url": wiki["url"]})

        if include_arxiv:
            papers = arxiv_search(topic, max_results=3)
            fetch_data["arxiv"] = papers
            for p in papers:
                sources.append({"title": p["title"], "content": p["summary"], "url": p["url"]})

        # 2. AI analysis
        analysis = engine.analyze_research(topic, sources)

        # 3. Generate a report
        report = engine.generate_research_report(topic, analysis["analysis"])

        return success({
            "topic": topic,
            "sources": fetch_data,
            "analysis": analysis["analysis"],
            "report": report,
            "sources_used": analysis["sources_used"],
            "model_id": model_id,
        })

    except Exception as e:
        traceback.print_exc()
        return error(str(e))


# ---------------------------------------------------------------------------
# Summarize text
# ---------------------------------------------------------------------------
@app.route("/api/summarize", methods=["POST"])
def summarize():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    style = data.get("style", "concise")
    model_id = data.get("model_id", Config.DEFAULT_MODEL)

    if not text:
        return error("text is required", 400)

    try:
        engine.model_id = model_id
        summary = engine.summarize(text, style=style)
        return success({"summary": summary, "style": style, "model_id": model_id})
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Ask a question
# ---------------------------------------------------------------------------
@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(force=True)
    question = data.get("question", "").strip()
    context = data.get("context", "")
    model_id = data.get("model_id", Config.DEFAULT_MODEL)

    if not question:
        return error("question is required", 400)

    try:
        engine.model_id = model_id
        answer = engine.answer_question(question, context)
        return success({"question": question, "answer": answer, "model_id": model_id})
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Analyze topic
# ---------------------------------------------------------------------------
@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    topic = data.get("topic", "").strip()
    sources = data.get("sources", [])
    model_id = data.get("model_id", Config.DEFAULT_MODEL)

    if not topic:
        return error("topic is required", 400)

    try:
        engine.model_id = model_id
        result = engine.analyze_research(topic, sources)
        return success(result)
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Generate research report
# ---------------------------------------------------------------------------
@app.route("/api/report", methods=["POST"])
def generate_report():
    data = request.get_json(force=True)
    topic = data.get("topic", "").strip()
    findings = data.get("findings", "").strip()
    model_id = data.get("model_id", Config.DEFAULT_MODEL)

    if not topic or not findings:
        return error("topic and findings are required", 400)

    try:
        engine.model_id = model_id
        report = engine.generate_research_report(topic, findings)
        return success({"topic": topic, "report": report, "model_id": model_id})
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# Extract URL content
# ---------------------------------------------------------------------------
@app.route("/api/extract-url", methods=["POST"])
def extract_url():
    data = request.get_json(force=True)
    url = data.get("url", "").strip()

    if not url:
        return error("url is required", 400)

    try:
        result = extract_url_content(url)
        if result["success"]:
            # Also summarize the extracted content
            summary = engine.summarize(result["content"])
            result["summary"] = summary
        return success(result)
    except Exception as e:
        return error(str(e))


# ---------------------------------------------------------------------------
# App entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  Research Agent — Flask API Server")
    print(f"  Running at: http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    print(f"  WatsonX URL: {Config.WATSONX_URL}")
    print(f"  Default Model: {Config.DEFAULT_MODEL}")
    print("=" * 60)
    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG,
    )
