import pytest
from pymilvus import connections, utility

from app.core.config import settings


pytestmark = pytest.mark.milvus


def test_connection():
    """
    Milvus 连接测试。

    目的：
    1. 确认 Milvus 服务可以连接
    2. 确认可以获取 Milvus 版本
    3. 不要 return True/False，pytest 测试里应该用 assert
    """

    host = settings.MILVUS_HOST
    port = settings.MILVUS_PORT

    print(f"尝试连接 Milvus: {host}:{port}")

    connections.connect(
        alias="default",
        host=host,
        port=port,
    )

    version = utility.get_server_version()

    print(f"✅ 连接成功！Milvus 版本：{version}")

    assert version is not None
    assert isinstance(version, str)
    assert len(version) > 0

    connections.disconnect(alias="default")