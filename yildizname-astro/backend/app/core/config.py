from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Yıldızname Astro API"
    source_code_url: str = "https://github.com/KULLANICI_ADIN/yildizname-astro"
    photon_url: str = "https://photon.komoot.io/api/"
    http_user_agent: str = "yildizname-astro/0.1 (open-source; contact: you@example.com)"
    cors_origins: list[str] = ["*"]

    # Used in later stages
    llm_api_key: str = ""
    supabase_url: str = ""
    supabase_key: str = ""


settings = Settings()
