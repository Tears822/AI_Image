"""
Image generation service.

Handles business logic for image generation, including preprocessing,
inference execution, and postprocessing for high-quality results.
"""

import base64
import time
from io import BytesIO
from typing import Optional

import torch
from PIL import Image
from diffusers import StableDiffusionImg2ImgPipeline
from loguru import logger

from app.core.config import get_settings
from app.models.model_manager import get_model_manager
from app.schemas.image import ArtStyle, ImageGenerationRequest, ImageGenerationResponse


class ImageGenerationService:
    """Service for generating personalized artistic images."""
    
    def __init__(self) -> None:
        """Initialize the image generation service."""
        self.settings = get_settings()
        self.model_manager = get_model_manager()
    
    def _preprocess_image(
        self, image: Image.Image, target_size: int
    ) -> Image.Image:
        """
        Preprocess input image for generation.
        
        Args:
            image: Input PIL Image
            target_size: Target size (width/height)
            
        Returns:
            Preprocessed PIL Image
        """
        # Convert to RGB if needed
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Resize maintaining aspect ratio with smart crop
        original_width, original_height = image.size
        aspect_ratio = original_width / original_height
        
        if aspect_ratio > 1:
            # Landscape
            new_width = target_size
            new_height = int(target_size / aspect_ratio)
        else:
            # Portrait or square
            new_height = target_size
            new_width = int(target_size * aspect_ratio)
        
        # Resize
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Center crop to exact size if needed
        if new_width != target_size or new_height != target_size:
            left = (new_width - target_size) // 2
            top = (new_height - target_size) // 2
            right = left + target_size
            bottom = top + target_size
            image = image.crop((left, top, right, bottom))
        
        return image
    
    def _build_style_prompt(
        self, style: ArtStyle, user_prompt: Optional[str] = None
    ) -> str:
        """
        Build optimized prompt for the given style.
        
        High-quality prompts are crucial for best results.
        
        Args:
            style: Artistic style
            user_prompt: Optional user-provided prompt
            
        Returns:
            Complete prompt string
        """
        # Style-specific trigger words and quality boosters
        style_prompts = {
            ArtStyle.DISNEY: "disney pixar style, 3d render, highly detailed, 8k, "
            "ray tracing, vibrant colors, professional lighting",
            ArtStyle.GHIBLI: "studio ghibli style, anime, hand-drawn, "
            "soft colors, whimsical, detailed background, miyazaki art style",
            ArtStyle.SIMPSONS: "the simpsons style, cartoon, yellow skin, "
            "animated series style, satirical, bright colors, sharp edges",
            ArtStyle.DRAGON_BALL: "dragon ball z style, anime, akira toriyama art, "
            "manga style, sharp features, vibrant hair colors, detailed shading",
        }
        
        base_prompt = style_prompts.get(style, "")
        
        if user_prompt:
            # Combine user prompt with style prompt
            return f"{base_prompt}, {user_prompt}"
        
        return base_prompt
    
    def _get_negative_prompt(
        self, custom_negative: Optional[str] = None
    ) -> str:
        """
        Get negative prompt for better quality.
        
        Args:
            custom_negative: Optional custom negative prompt
            
        Returns:
            Negative prompt string
        """
        default_negative = (
            "blurry, low quality, distorted, artifacts, bad anatomy, "
            "poor lighting, watermark, signature, text, jpeg artifacts, "
            "noise, grain, out of frame, ugly, duplicate, mutilated"
        )
        
        if custom_negative:
            return f"{default_negative}, {custom_negative}"
        
        return default_negative
    
    async def generate_image(
        self, request: ImageGenerationRequest, input_image: Image.Image
    ) -> ImageGenerationResponse:
        """
        Generate an artistic image from input photo.
        
        Args:
            request: Generation request with parameters
            input_image: Input photo to transform
            
        Returns:
            ImageGenerationResponse with generated image
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting image generation for style: {request.style.value}")
            
            # Preprocess input image
            processed_image = self._preprocess_image(
                input_image, request.image_size
            )
            logger.debug(f"Image preprocessed to {request.image_size}x{request.image_size}")
            
            # Get pipeline for the requested style
            pipeline = self.model_manager.get_pipeline(request.style)
            
            # Build prompts
            prompt = self._build_style_prompt(request.style, request.prompt)
            negative_prompt = self._get_negative_prompt(request.negative_prompt)
            
            logger.debug(f"Prompt: {prompt[:100]}...")
            
            # Prepare generator for reproducibility
            generator: Optional[torch.Generator] = None
            if request.seed is not None:
                generator = torch.Generator(device=self.model_manager._device).manual_seed(
                    request.seed
                )
            
            # Generate image
            logger.debug("Starting inference...")
            with torch.cuda.amp.autocast() if self.settings.device == "cuda" else torch.no_grad():
                output = pipeline(
                    prompt=prompt,
                    image=processed_image,
                    negative_prompt=negative_prompt,
                    guidance_scale=request.guidance_scale,
                    num_inference_steps=request.num_inference_steps,
                    strength=request.strength,
                    generator=generator,
                )
            
            generated_image = output.images[0]
            
            # Postprocessing (optional upscaling can be added here)
            # For now, just return the generated image
            
            # Convert to base64 for API response
            buffer = BytesIO()
            generated_image.save(buffer, format="PNG")
            image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
            
            processing_time = time.time() - start_time
            
            logger.info(
                f"Image generation completed in {processing_time:.2f}s for style: {request.style.value}"
            )
            
            return ImageGenerationResponse(
                success=True,
                image_base64=image_base64,
                style=request.style,
                metadata={
                    "seed": request.seed,
                    "steps": request.num_inference_steps,
                    "guidance_scale": request.guidance_scale,
                    "strength": request.strength,
                    "image_size": request.image_size,
                },
                processing_time=processing_time,
            )
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}", exc_info=True)
            raise
