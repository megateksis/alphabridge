#!/bin/bash
cd /www/wwwroot/alphabridge/instagram-api
pkill -f "uvicorn|app.main" 2>/dev/null
sleep 1
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/uvicorn_test.log 2>&1 &
sleep 5
echo "=== Log do servidor ==="
head -20 /tmp/uvicorn_test.log
echo ""
echo "=== Testando GET / ==="
curl -s http://localhost:8000/ | head -20
echo ""
echo "=== Testando GET /static/login.html ==="
curl -sI http://localhost:8000/static/login.html | head -5
