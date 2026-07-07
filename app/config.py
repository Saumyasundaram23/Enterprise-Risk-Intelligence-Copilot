from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384

    chroma_persist_dir: str = "./data/chroma_db"
    chunk_size: int = 512
    chunk_overlap: int = 64
    retrieval_top_k: int = 25
    rerank_top_k: int = 5

    sql_row_limit: int = 500
    max_query_tokens: int = 4096
    confidence_threshold: float = 0.6

    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
POLICIES_DIR = DATA_DIR / "sample_policies"
REPORTS_DIR = DATA_DIR / "sample_risk_reports"
STRUCTURED_DIR = DATA_DIR / "sample_structured"
