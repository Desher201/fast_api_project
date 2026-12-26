from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class App(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8080



class Setting(BaseSettings):
    app: App = App()

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
    )
