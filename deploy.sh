#!/bin/bash
set -e
echo "1. Installing dependencies..."
pip install -r requirements.txt
echo "2. Starting server on port 8080..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8080 > server.log 2>&1 &
echo "Deployment success. Server running in background."
