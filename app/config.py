from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "local"
    aws_region: str = "us-east-1"
    cognito_user_pool_id: str = ""
    cognito_app_client_id: str = ""
    database_url: str = "sqlite:///./secure_food.db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cognito_issuer(self) -> str:
        if not self.cognito_user_pool_id:
            return ""
        return f"https://cognito-idp.{self.aws_region}.amazonaws.com/{self.cognito_user_pool_id}"

settings = Settings()
