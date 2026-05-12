from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parent.parent
_ENV_PATH = _BACKEND_ROOT / ".env"


class Settings(BaseSettings):
    app_env: str = "dev"  # Options: 'dev', 'prod', etc.
    encryption_key: str | None = None  # Reminder: Generate and set ENCRYPTION_KEY in backend/.env

    @computed_field
    @property
    def is_prod(self) -> bool:
        return self.app_env.lower() == "prod"

    @computed_field
    @property
    def is_dev(self) -> bool:
        return self.app_env.lower() == "dev"
    model_config = SettingsConfigDict(
        env_file=_ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Microsoft Entra / Azure
    AZURE_TENANT_ID: str | None = None
    AZURE_CLIENT_ID: str | None = None
    AZURE_CLIENT_SECRET: str | None = None
    AZURE_SUBSCRIPTION_ID: str | None = None

    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str | None = None
    AZURE_OPENAI_API_KEY: str | None = None
    AZURE_OPENAI_API_VERSION: str = "2024-08-01-preview"
    AZURE_OPENAI_CHAT_DEPLOYMENT: str | None = None
    AZURE_OPENAI_EMBEDDING_DEPLOYMENT: str | None = None

    # Azure Blob Storage
    AZURE_STORAGE_ACCOUNT_NAME: str | None = None
    AZURE_STORAGE_ACCOUNT_KEY: str | None = None
    AZURE_STORAGE_CONNECTION_STRING: str | None = None
    AZURE_STORAGE_CONTAINER: str | None = None

    # Azure Database for PostgreSQL
    POSTGRES_HOST: str | None = None
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str | None = None
    POSTGRES_PASSWORD: str | None = None
    POSTGRES_DATABASE: str | None = None
    POSTGRES_SSL_MODE: str = "require"
    DATABASE_URL: str | None = None

    # Microsoft Agent Framework
    AGENT_FRAMEWORK_CHAT_DEPLOYMENT: str | None = None
    AGENT_FRAMEWORK_EMBEDDING_DEPLOYMENT: str | None = None
    AGENT_FRAMEWORK_MAX_ITERATIONS: int = 10
    AGENT_FRAMEWORK_TIMEOUT_SECONDS: int = 120

    # Azure AI Search
    AZURE_SEARCH_ENDPOINT: str | None = None
    AZURE_SEARCH_API_KEY: str | None = None
    AZURE_SEARCH_INDEX_NAME: str | None = None
    AZURE_SEARCH_SEMANTIC_CONFIGURATION_NAME: str | None = None

    # Power BI
    POWERBI_TENANT_ID: str | None = None
    POWERBI_CLIENT_ID: str | None = None
    POWERBI_CLIENT_SECRET: str | None = None
    POWERBI_WORKSPACE_ID: str | None = None
    POWERBI_REPORT_ID: str | None = None
    POWERBI_DATASET_ID: str | None = None

    # Azure App Service
    AZURE_APP_SERVICE_URL: str | None = None
    AZURE_APP_SERVICE_NAME: str | None = None
    AZURE_APP_SERVICE_RESOURCE_GROUP: str | None = None
    AZURE_APP_SERVICE_SUBSCRIPTION_ID: str | None = None

    # Azure Functions
    AZURE_FUNCTIONS_BASE_URL: str | None = None
    AZURE_FUNCTIONS_HOST_KEY: str | None = None
    AZURE_FUNCTIONS_APP_NAME: str | None = None
    AZURE_FUNCTIONS_RESOURCE_GROUP: str | None = None
    AZURE_WEBJOBS_STORAGE: str | None = None
    
    # Azure Service Bus
    SERVICEBUS_CONNECTION_STRING: str | None = None
    SERVICEBUS_QUEUE_NAME: str | None = None

    @computed_field
    @property
    def resolved_database_url(self) -> str | None:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        if not self.POSTGRES_HOST or not self.POSTGRES_USER:
            return None
        password = quote_plus(self.POSTGRES_PASSWORD or "")
        user = quote_plus(self.POSTGRES_USER)
        db = self.POSTGRES_DATABASE or "postgres"
        ssl = self.POSTGRES_SSL_MODE or "require"
        return (
            f"postgresql://{user}:{password}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{db}"
            f"?sslmode={quote_plus(ssl)}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
