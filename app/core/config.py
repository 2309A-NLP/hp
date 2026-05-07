import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings:
    MILVUS_HOST: str = os.getenv("MILVUS_HOST", "localhost")
    MILVUS_PORT: int = int(os.getenv("MILVUS_PORT", 19530))
    
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    
    # 动态构建数据库 URL，确保 data 目录存在
    DATA_DIR = BASE_DIR / "data"
    DATA_DIR.mkdir(exist_ok=True)
    DB_PATH = DATA_DIR / "app.db"
    DATABASE_URL: str = f"sqlite:///{DB_PATH}"
    
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "")
    RAG_SCORE_THRESHOLD: float = 0.75
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    RERANK_MODEL: str = os.getenv("RERANK_MODEL", "BAAI/bge-reranker-v2-m3")
    
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    RAG_SCORE_THRESHOLD: float = 0.75
settings = Settings()