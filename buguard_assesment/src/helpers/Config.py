from pydantic_settings import BaseSettings

class settings(BaseSettings):
    APP_NAME: str
    GROQ_API_KEY: str
    DATABASE_URL: str
    BASE_URL: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
def get_settings():
    return settings()