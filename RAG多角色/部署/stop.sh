#!/usr/bin/env bash
# 停止 PersonaRAG 服务
set -e

PORT=8080

PID=$(lsof -ti:$PORT 2>/dev/null)
if [ -n "$PID" ]; then
    echo "🛑 停止 PersonaRAG (PID: $PID, Port: $PORT)..."
    kill -9 $PID 2>/dev/null || true
    echo "✅ 已停止"
else
    echo "ℹ️  没有发现运行在端口 $PORT 的进程"
fi
