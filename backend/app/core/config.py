from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./student_management.db"
    
    # Security
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # ML Model paths
    recommendation_model_path: str = "ml_models/recommendation_model.pkl"
    grade_prediction_model_path: str = "ml_models/grade_prediction_model.pkl"
    at_risk_model_path: str = "ml_models/at_risk_model.pkl"
    
    class Config:
        env_file = ".env"

settings = Settings()
