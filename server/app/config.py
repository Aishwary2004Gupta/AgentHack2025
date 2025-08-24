from pydantic import BaseModel
from functools import lru_cache
import os

class Settings(BaseModel):
    use_portia: bool = os.getenv("USE_PORTIA", "true").lower() == "true"
    portia_api_key: str | None = os.getenv("PORTIA_API_KEY")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    mistral_api_key: str | None = os.getenv("MISTRAL_API_KEY")
    google_api_key: str | None = os.getenv("GOOGLE_API_KEY")
    azure_openai_api_key: str | None = os.getenv("AZURE_OPENAI_API_KEY")
    tavily_api_key: str | None = os.getenv("TAVILY_API_KEY")

    @property
    def portia_enabled(self) -> bool:
        # Require Portia key + at least one LLM key if use_portia is true
        llm_present = any([self.openai_api_key, self.anthropic_api_key, self.mistral_api_key, self.google_api_key, self.azure_openai_api_key])
        return self.use_portia and bool(self.portia_api_key) and llm_present

@lru_cache
def get_settings() -> Settings:
    return Settings()