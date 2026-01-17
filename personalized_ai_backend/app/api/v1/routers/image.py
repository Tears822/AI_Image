"""
Image generation API endpoints.

Provides endpoints for transforming photos into artistic styles.
"""

import io
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse
from loguru import logger
from PIL import Image

from app.core.config import get_settings
from app.schemas.image import (
    ArtStyle,
    ImageGenerationRequest,
    ImageGenerationResponse,
)
from app.services.image_service import ImageGenerationService

router = APIRouter()
settings = get_settings()
image_service = ImageGenerationService()


def _validate_image_file(file: UploadFile) -> None:
    """
    Validate uploaded image file.
    
    Args:
        file: Uploaded file
        
    Raises:
        HTTPException: If file is invalid
    """
    # Check file extension
    if file.filename:
        file_ext = file.filename.split(".")[-1].lower()
        if file_ext not in settings.allowed_extensions_list:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File extension not allowed. Allowed: {settings.allowed_extensions}",
            )
    
    # Check file size (basic check)
    # Full size check should be done after reading the file


@router.post(
    "/generate",
    response_model=ImageGenerationResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate artistic image",
    description=(
        "Transform an uploaded photo into an artistic style. "
        "Supports multiple styles: Disney, Ghibli, Simpsons, and Dragon Ball."
    ),
)
async def generate_image(
    image: UploadFile = File(..., description="Input photo to transform"),
    style: str = Form(..., description="Artistic style to apply"),
    prompt: Optional[str] = Form(
        None, description="Additional prompt for customization"
    ),
    negative_prompt: Optional[str] = Form(
        None, description="Negative prompt to avoid unwanted features"
    ),
    guidance_scale: float = Form(
        settings.default_guidance_scale,
        ge=1.0,
        le=20.0,
        description="Classifier-free guidance scale",
    ),
    num_inference_steps: int = Form(
        settings.default_num_inference_steps,
        ge=10,
        le=100,
        description="Number of denoising steps",
    ),
    strength: float = Form(
        settings.default_strength,
        ge=0.0,
        le=1.0,
        description="Transformation strength",
    ),
    seed: Optional[int] = Form(None, description="Random seed for reproducibility"),
    image_size: int = Form(
        settings.default_image_size,
        ge=256,
        le=1024,
        description="Output image size",
    ),
) -> ImageGenerationResponse:
    """
    Generate an artistic image from an uploaded photo.
    
    This endpoint accepts an image file and style parameters, then generates
    a transformed version in the requested artistic style.
    
    Args:
        image: Uploaded image file
        style: Artistic style (disney, ghibli, simpsons, dragonball)
        prompt: Optional custom prompt
        negative_prompt: Optional negative prompt
        guidance_scale: Guidance scale (1-20)
        num_inference_steps: Number of inference steps (10-100)
        strength: Transformation strength (0.0-1.0)
        seed: Optional seed for reproducibility
        image_size: Output image size (256-1024)
        
    Returns:
        ImageGenerationResponse with generated image as base64
        
    Raises:
        HTTPException: If validation fails or generation errors occur
    """
    try:
        # Validate image file
        _validate_image_file(image)
        
        # Parse and validate style
        try:
            art_style = ArtStyle(style.lower())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid style. Valid styles: {[s.value for s in ArtStyle]}",
            )
        
        # Read and validate image
        image_bytes = await image.read()
        
        # Check file size
        if len(image_bytes) > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {settings.max_upload_size_mb}MB",
            )
        
        # Load PIL Image
        try:
            pil_image = Image.open(io.BytesIO(image_bytes))
            pil_image.verify()  # Verify it's a valid image
            pil_image = Image.open(io.BytesIO(image_bytes))  # Reopen after verify
        except Exception as e:
            logger.error(f"Failed to load image: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image file",
            )
        
        # Build request object
        request = ImageGenerationRequest(
            style=art_style,
            prompt=prompt,
            negative_prompt=negative_prompt,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps,
            strength=strength,
            seed=seed,
            image_size=image_size,
        )
        
        # Generate image
        response = await image_service.generate_image(request, pil_image)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generate_image: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Image generation failed. Please try again.",
        )
