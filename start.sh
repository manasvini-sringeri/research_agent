#!/usr/bin/env bash
# Research Agent startup script for Linux/macOS
set -e

echo "============================================================"
echo "  Research Agent — Starting Services"
echo "============================================================"

# Install dependencies
echo "[1/3] Installing dependencies..."
pip install -r requirements.txt -q

# Start Flask in background
echo "[2/3] Starting Flask API on http://localhost:5001 ..."
python app.py &
FLASK_PID=$!
echo "       Flask PID: $FLASK_PID"

sleep 2

# Start Streamlit
echo "[3/3] Starting Streamlit UI on http://localhost:8501 ..."
streamlit run streamlit_app.py --server.port 8501 --server.headless false &
STREAMLIT_PID=$!
echo "       Streamlit PID: $STREAMLIT_PID"

echo ""
echo "============================================================"
echo "  Research Agent is running!"
echo "  Flask API:    http://localhost:5001"
echo "  Streamlit UI: http://localhost:8501"
echo "============================================================"

# Wait for both processes
wait $FLASK_PID $STREAMLIT_PID
