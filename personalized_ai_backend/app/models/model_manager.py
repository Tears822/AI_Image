"""
Model Manager for loading and managing Stable Diffusion models with LoRA adapters.

This module provides high-quality model management with support for:
- Base model caching
- Dynamic LoRA adapter loading
- Memory-efficient model switching
- Quality-focused inference configuration
"""

import gc
from pathlib import Path
from typing import Optional

import torch
from diffusers import (
    DPMSolverMultistepScheduler,
    EulerAncestralDiscreteScheduler,
    StableDiffusionImg2ImgPipeline,
)
from loguru import logger
from peft import PeftModel

from app.core.config import Settings, get_settings
from app.schemas.image import ArtStyle


class ModelManager:
    """
    Manages Stable Diffusion models and LoRA adapters.
    
    Provides efficient model loading, caching, and style switching
    for high-quality image generation.
    """
    
    def __init__(self, settings: Optional[Settings] = None) -> None:
        """
        Initialize ModelManager.
        
        Args:
            settings: Application settings (uses get_settings() if None)
        """
        self.settings = settings or get_settings()
        self._base_pipeline: Optional[StableDiffusionImg2ImgPipeline] = None
        self._current_style: Optional[ArtStyle] = None
        self._device = self._get_device()
        self._torch_dtype = self._get_torch_dtype()
        
        # Ensure model directories exist
        self._setup_directories()
    
    def _get_device(self) -> torch.device:
        """
        Get the appropriate device for model execution.
        
        Auto-detects GPU/CPU based on settings:
        - "auto": Automatically detect and use GPU if available, otherwise CPU
        - "cuda": Force CUDA (will use CPU if CUDA unavailable)
        - "cpu": Force CPU
        """
        if self.settings.device == "auto":
            # Auto-detect: prefer GPU if available
            if torch.cuda.is_available():
                device = torch.device("cuda")
                logger.info(f"[AUTO-DETECT] Using GPU: {torch.cuda.get_device_name(0)}")
                logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            else:
                device = torch.device("cpu")
                logger.info("[AUTO-DETECT] GPU not available, using CPU mode")
        elif self.settings.device.lower() == "cuda":
            if torch.cuda.is_available():
                device = torch.device("cuda")
                logger.info(f"[FORCED] Using GPU: {torch.cuda.get_device_name(0)}")
                logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            else:
                device = torch.device("cpu")
                logger.warning("[FORCED CUDA] CUDA not available, falling back to CPU")
        else:
            # Force CPU
            device = torch.device("cpu")
            logger.info("[FORCED] Using CPU mode")
        
        return device
    
    def _get_torch_dtype(self) -> torch.dtype:
        """
        Get torch dtype based on settings.
        
        Automatically uses float32 for CPU (float16 not well supported on CPU).
        Uses float16 for GPU if specified, otherwise float32.
        """
        if self.settings.torch_dtype == "float16":
            # Only use float16 on GPU (not well supported on CPU)
            if self._device.type == "cuda":
                return torch.float16
            else:
                logger.debug("float16 requested but using CPU, falling back to float32")
                return torch.float32
        return torch.float32
    
    def _setup_directories(self) -> None:
        """Create necessary directories for models."""
        Path(self.settings.models_dir).mkdir(parents=True, exist_ok=True)
        Path(self.settings.lora_base_path).mkdir(parents=True, exist_ok=True)
    
    def _get_lora_path(self, style: ArtStyle) -> Path:
        """
        Get the path to LoRA adapter for a given style.
        
        Args:
            style: Artistic style
            
        Returns:
            Path to LoRA adapter directory
        """
        lora_path = Path(self.settings.lora_base_path) / style.value
        return lora_path
    
    def get_lora_path(self, style: ArtStyle) -> Path:
        """
        Get the path to LoRA adapter for a given style (public method).
        
        Args:
            style: Artistic style
            
        Returns:
            Path to LoRA adapter directory
        """
        return self._get_lora_path(style)
    
    def _is_lora_available(self, style: ArtStyle) -> bool:
        """
        Check if LoRA adapter is available for a style.
        
        Args:
            style: Artistic style
            
        Returns:
            True if LoRA adapter exists and is valid
        """
        lora_path = self._get_lora_path(style)
        # Check for common LoRA file patterns
        return (
            (lora_path / "adapter_model.safetensors").exists()
            or (lora_path / "adapter_model.bin").exists()
            or (lora_path / "pytorch_lora_weights.safetensors").exists()
            or (lora_path / "pytorch_lora_weights.bin").exists()
        )
    
    def load_base_model(self) -> None:
        """
        Load the base Stable Diffusion model.
        
        The base model is loaded once and cached for reuse.
        Applies memory optimizations based on settings.
        """
        if self._base_pipeline is not None:
            logger.debug("Base model already loaded")
            return
        
        logger.info(f"Loading base model: {self.settings.base_model_id}")
        
        try:
            self._base_pipeline = StableDiffusionImg2ImgPipeline.from_pretrained(
                self.settings.base_model_id,
                torch_dtype=self._torch_dtype,
                safety_checker=None,  # Disable safety checker for performance
                requires_safety_checker=False,
            )
            self._base_pipeline = self._base_pipeline.to(self._device)
            
            # Apply memory optimizations
            self._apply_optimizations()
            
            # Use high-quality scheduler for better results
            self._base_pipeline.scheduler = DPMSolverMultistepScheduler.from_config(
                self._base_pipeline.scheduler.config,
                use_karras_sigmas=True,  # Better quality
            )
            
            logger.info("Base model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load base model: {e}")
            raise
    
    def _apply_optimizations(self) -> None:
        """Apply memory and performance optimizations to the pipeline."""
        if self._base_pipeline is None:
            return
        
        # Attention slicing for memory efficiency
        if self.settings.enable_attention_slicing:
            try:
                self._base_pipeline.enable_attention_slicing()
                logger.debug("Enabled attention slicing")
            except Exception as e:
                logger.warning(f"Could not enable attention slicing: {e}")
        
        # VAE slicing for memory efficiency
        if self.settings.enable_vae_slicing:
            try:
                self._base_pipeline.vae.enable_slicing()
                logger.debug("Enabled VAE slicing")
            except Exception as e:
                logger.warning(f"Could not enable VAE slicing: {e}")
        
        # CPU offload for very low VRAM scenarios
        if self.settings.enable_cpu_offload:
            try:
                self._base_pipeline.enable_sequential_cpu_offload()
                logger.debug("Enabled CPU offload")
            except Exception as e:
                logger.warning(f"Could not enable CPU offload: {e}")
        
        # XFormers for memory efficiency and speed (if available)
        if self.settings.use_xformers:
            try:
                self._base_pipeline.enable_xformers_memory_efficient_attention()
                logger.debug("Enabled xFormers memory efficient attention")
            except Exception as e:
                logger.warning(f"Could not enable xFormers: {e}")
    
    def load_style(self, style: ArtStyle) -> None:
        """
        Load a specific style's LoRA adapter.
        
        This method loads the base model if not already loaded,
        then attaches the LoRA adapter for the requested style.
        
        Args:
            style: Artistic style to load
        """
        # Load base model if needed
        if self._base_pipeline is None:
            self.load_base_model()
        
        # Check if LoRA is available
        if not self._is_lora_available(style):
            logger.warning(f"LoRA adapter not found for style: {style.value}")
            logger.info("Using base model without LoRA adapter")
            self._current_style = style
            return
        
        # If same style already loaded, skip
        if self._current_style == style:
            logger.debug(f"Style {style.value} already loaded")
            return
        
        # Load LoRA adapter
        lora_path = self._get_lora_path(style)
        logger.info(f"Loading LoRA adapter for style: {style.value} from {lora_path}")
        
        try:
            # Load LoRA weights using PEFT
            # Note: This is a placeholder - actual implementation depends on LoRA format
            # If using diffusers-compatible LoRA:
            self._base_pipeline.load_lora_weights(str(lora_path))
            self._base_pipeline.fuse_lora()  # Fuse for faster inference
            
            self._current_style = style
            logger.info(f"LoRA adapter loaded successfully for style: {style.value}")
            
        except Exception as e:
            logger.error(f"Failed to load LoRA adapter: {e}")
            raise
    
    def get_pipeline(self, style: ArtStyle) -> StableDiffusionImg2ImgPipeline:
        """
        Get the pipeline for a specific style.
        
        Loads the base model and style adapter if needed.
        
        Args:
            style: Artistic style
            
        Returns:
            Configured pipeline ready for inference
        """
        self.load_style(style)
        
        if self._base_pipeline is None:
            raise RuntimeError("Base pipeline not loaded")
        
        return self._base_pipeline
    
    def unload_models(self) -> None:
        """Unload all models to free memory."""
        if self._base_pipeline is not None:
            del self._base_pipeline
            self._base_pipeline = None
        
        self._current_style = None
        
        # Clear CUDA cache
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        gc.collect()
        logger.info("Models unloaded, memory freed")
    
    def is_style_available(self, style: ArtStyle) -> bool:
        """
        Check if a style is available (LoRA adapter exists).
        
        Args:
            style: Artistic style
            
        Returns:
            True if style is available
        """
        # Base model can always be used (even without LoRA)
        # But we check for LoRA availability for better quality
        return self._is_lora_available(style)
    
    def get_current_style(self) -> Optional[ArtStyle]:
        """Get the currently loaded style."""
        return self._current_style


# Global model manager instance (singleton pattern)
_model_manager: Optional[ModelManager] = None


def get_model_manager() -> ModelManager:
    """
    Get the global model manager instance.
    
    Returns:
        ModelManager: Global model manager instance
    """
    global _model_manager
    if _model_manager is None:
        _model_manager = ModelManager()
    return _model_manager
