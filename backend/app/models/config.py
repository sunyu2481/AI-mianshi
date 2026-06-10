from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float
from datetime import datetime
from ..core.database import Base


class ModelConfig(Base):
    __tablename__ = "model_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    base_url = Column(String(500), nullable=False)
    api_key = Column(String(500), nullable=False)
    model_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "analyze" | "import"
    max_output_tokens = Column(Integer, default=8192)
    temperature = Column(Float, default=0.7)
    top_p = Column(Float, default=0.95)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def api_key_masked(self) -> str | None:
        if not self.api_key:
            return None
        key = self.api_key
        if len(key) < 8:
            return "***"
        return f"{key[:3]}...{key[-4:]}"


class Prompt(Base):
    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    prompt_type = Column(String(50), unique=True, nullable=False)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SystemConfig(Base):
    __tablename__ = "system_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(String(500), nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SpeechConfig(Base):
    __tablename__ = "speech_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    provider = Column(String(20), nullable=False)  # "web_speech" | "whisper" | "doubao"
    whisper_api_url = Column(String(500), nullable=True)
    whisper_api_key = Column(String(500), nullable=True)
    whisper_model = Column(String(100), nullable=True, default="whisper-1")
    doubao_api_key = Column(String(500), nullable=True)  # 豆包极速版 X-Api-Key（新版控制台单 key）
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
