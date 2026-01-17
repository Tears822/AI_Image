"""
Application configuration management.

Uses Pydantic Settings for type-safe configuration with environment variable support.
"""

from functools import lru_cache
from typing import List, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation and type hints."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Application
    app_name: str = "Personalized AI Image Generation Backend"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    
    # Model Configuration
    base_model_id: str = "runwayml/stable-diffusion-v1-5"
    torch_dtype: Literal["float16", "float32"] = "float16"
    device: str = "auto"  # "auto" will auto-detect GPU/CPU, or specify "cuda"/"cpu"
    
    @field_validator("device")
    @classmethod
    def validate_device(cls, v: str) -> str:
        """Validate device setting."""
        valid_devices = ["auto", "cuda", "cpu"]
        v_lower = v.lower()
        if v_lower not in valid_devices:
            raise ValueError(f"device must be one of {valid_devices}")
        return v_lower
    
    # Model Paths
    models_dir: str = "./models"
    lora_base_path: str = "./models/lora"
    
    # Inference Defaults
    default_guidance_scale: float = 7.5
    default_num_inference_steps: int = 50
    default_strength: float = 0.7
    default_image_size: int = 512
    
    # Memory Optimization
    enable_attention_slicing: bool = True
    enable_vae_slicing: bool = True
    enable_cpu_offload: bool = False
    use_xformers: bool = True
    enable_memory_efficient_attention: bool = True
    
    # Quality Settings
    preload_models: bool = False  # Set to True to preload models on startup
    
    # File Upload
    max_upload_size_mb: int = 10
    allowed_extensions: str = "jpg,jpeg,png,webp"
    
    # CORS
    cors_origins: str = "*"  # Comma-separated list or "*" for all
    
    @field_validator("torch_dtype")
    @classmethod
    def validate_torch_dtype(cls, v: str) -> str:
        """Validate torch dtype."""
        if v not in ["float16", "float32"]:
            raise ValueError("torch_dtype must be 'float16' or 'float32'")
        return v
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v.upper()
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed file extensions as a list."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    @property
    def max_upload_size_bytes(self) -> int:
        """Get max upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Application settings instance
    """
    return Settings()
