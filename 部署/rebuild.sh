#!/usr/bin/env bash
# 重新构建 PersonaRAG（重新安装依赖 + 运行测试）
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

echo "🔄 重新构建 PersonaRAG..."

# 停止现有服务
bash "$SCRIPT_DIR/stop.sh" 2>/dev/null || true

# 重建 venv
echo "📦 重建虚拟环境..."
rm -rf .venv
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 运行测试
echo "🧪 运行测试..."
.venv/bin/python -m pytest tests/ -v --tb=short

echo ""
echo "✅ 构建完成，运行 bash 部署/start.sh 启动服务"
