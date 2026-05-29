#!/usr/bin/env bash
# 启动 PersonaRAG 服务
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# 检查 .env
if [ ! -f .env ]; then
    echo "❌ .env 文件不存在，请先执行: cp .env.example .env"
    exit 1
fi

# 检查 venv
if [ ! -d .venv ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
fi

# 加载环境变量
set -a
source .env
set +a

# 启动
echo "🚀 启动 PersonaRAG..."
echo "   前端: http://localhost:8080"
echo "   API:  http://localhost:8080/docs"
echo "   日志: http://localhost:8080/api/logs"
echo ""

.venv/bin/uvicorn app.app:app --host 0.0.0.0 --port 8080
