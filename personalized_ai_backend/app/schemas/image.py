"""
Pydantic schemas for image generation requests and responses.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ArtStyle(str, Enum):
    """Supported artistic styles."""
    
    DISNEY = "disney"
    GHIBLI = "ghibli"
    SIMPSONS = "simpsons"
    DRAGON_BALL = "dragonball"


class ImageGenerationRequest(BaseModel):
    """Request schema for image generation."""
    
    style: ArtStyle = Field(..., description="Artistic style to apply")
    prompt: Optional[str] = Field(
        None,
        description="Additional prompt for style customization",
        max_length=500,
    )
    negative_prompt: Optional[str] = Field(
        None,
        description="Negative prompt to avoid unwanted features",
        max_length=500,
    )
    guidance_scale: float = Field(
        7.5,
        ge=1.0,
        le=20.0,
        description="Classifier-free guidance scale (1-20)",
    )
    num_inference_steps: int = Field(
        50,
        ge=10,
        le=100,
        description="Number of denoising steps (10-100)",
    )
    strength: float = Field(
        0.7,
        ge=0.0,
        le=1.0,
        description="Transformation strength (0.0-1.0)",
    )
    seed: Optional[int] = Field(
        None,
        description="Random seed for reproducibility",
    )
    image_size: int = Field(
        512,
        ge=256,
        le=1024,
        description="Output image size (256-1024)",
    )
    
    @field_validator("image_size")
    @classmethod
    def validate_image_size(cls, v: int) -> int:
        """Validate and round image size to common dimensions."""
        # Round to nearest multiple of 8 (required by Stable Diffusion)
        return ((v + 4) // 8) * 8


class ImageGenerationResponse(BaseModel):
    """Response schema for image generation."""
    
    success: bool = Field(..., description="Whether generation was successful")
    image_url: Optional[str] = Field(None, description="URL to generated image")
    image_base64: Optional[str] = Field(None, description="Base64 encoded image")
    style: ArtStyle = Field(..., description="Applied style")
    metadata: dict = Field(..., description="Generation metadata (seed, steps, etc.)")
    processing_time: float = Field(..., description="Generation time in seconds")


class StyleInfo(BaseModel):
    """Information about an available style."""
    
    name: str = Field(..., description="Style name")
    identifier: str = Field(..., description="Style identifier")
    description: str = Field(..., description="Style description")
    available: bool = Field(..., description="Whether style is available")
    lora_path: Optional[str] = Field(None, description="Path to LoRA adapter")


class StylesListResponse(BaseModel):
    """Response schema for available styles list."""
    
    styles: list[StyleInfo] = Field(..., description="List of available styles")
