from pathlib import Path
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class App(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8080
    sql_db_path: Path


class Setting(BaseSettings):
    app: App

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_nested_delimiter="__",
    )
