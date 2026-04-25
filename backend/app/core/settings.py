from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    app_env: str = 'development'
    api_host: str = '0.0.0.0'
    api_port: int = 8000
    mongo_uri: str = 'mongodb://localhost:27017'
    mongo_db: str = 'rag'
    qdrant_url: str = 'http://localhost:6333'
    qdrant_collection: str = 'rag_documents'
    neo4j_uri: str = 'bolt://localhost:7687'
    neo4j_user: str = 'neo4j'
    neo4j_password: str = 'neo4jpassword'

    llm_provider: str = 'ollama'
    llm_model: str = 'llama3.1'
    embedding_provider: str = 'ollama'
    embedding_model: str = 'nomic-embed-text'

    ollama_base_url: str = 'http://localhost:11434'
    openai_api_key: str = ''
    openai_base_url: str = 'https://api.openai.com/v1'
    openai_chat_model: str = 'gpt-4o-mini'
    openai_embedding_model: str = 'text-embedding-3-small'
    request_timeout_seconds: float = 20.0
    provider_max_retries: int = 2
    storage_backend: str = 'memory'


settings = Settings()
