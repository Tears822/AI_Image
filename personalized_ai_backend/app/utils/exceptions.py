"""
Custom exception classes for the application.
"""


class ImageGenerationError(Exception):
    """Base exception for image generation errors."""
    pass


class ModelLoadError(Exception):
    """Exception raised when model loading fails."""
    pass


class LoRALoadError(Exception):
    """Exception raised when LoRA adapter loading fails."""
    pass


class InvalidImageError(Exception):
    """Exception raised for invalid image files."""
    pass


class StyleNotFoundError(Exception):
    """Exception raised when requested style is not found."""
    pass
