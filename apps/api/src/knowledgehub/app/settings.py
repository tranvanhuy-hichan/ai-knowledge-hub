from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="KH_", env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str = Field(min_length=32)  # no default: a missing secret must stop the start
    jwt_ttl_hours: int = 24 * 7
    cors_origins: list[str] = ["http://localhost:3100"]
    app_url: str = "http://localhost:3100"
    data_dir: Path = Path(".local/files")
    max_upload_mb: int = 50

    llm_base_url: str = "http://127.0.0.1:11434/v1"
    llm_api_key: str = ""
    llm_model: str = "qwen3-4b-instruct-8k"  # infra/qwen3-4b-instruct.Modelfile
    llm_reasoning_effort: str = ""  # e.g. "low" for Gemini
    embedding_base_url: str = ""  # empty: same server as the LLM
    embedding_api_key: str = ""
    embedding_model: str = "qwen3-embedding-0.6b-cpu"  # infra/qwen3-embedding.Modelfile
    # Qwen3 embedding wants the task named before a question; empty for models such as bge-m3
    embedding_query_instruction: str = "Given a web search query, retrieve relevant passages that answer the query"
    min_similarity: float = 0.4  # with Qwen3: related passages from 0.5 up, unrelated below 0.3
    rerank_url: str = ""  # llama.cpp server with --rerank; empty: keep the order of the search
    rerank_min_score: float = 0.05  # unrelated passages score below 0.02, the weakest right one seen 0.07

    storage_adapter: str = "local"  # local, minio
    minio_endpoint: str = "127.0.0.1:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "knowledgehub"
    minio_secure: bool = False

    email_adapter: str = "console"  # console, smtp
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    google_client_id: str = ""
