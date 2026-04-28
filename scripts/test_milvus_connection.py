import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymilvus import connections, utility
from app.core.config import settings

def test_connection():
    print(f"尝试连接 Milvus: {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
    try:
        connections.connect(
            host=settings.MILVUS_HOST,
            port=settings.MILVUS_PORT,
            timeout=5
        )
        version = utility.get_server_version()
        print(f"✅ 连接成功！Milvus 版本: {version}")
        return True
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

if __name__ == "__main__":
    test_connection()