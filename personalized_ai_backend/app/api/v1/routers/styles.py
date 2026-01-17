"""
Styles API endpoints.

Provides information about available artistic styles.
"""

from fastapi import APIRouter, HTTPException

from app.models.model_manager import get_model_manager
from app.schemas.image import ArtStyle, StyleInfo, StylesListResponse

router = APIRouter()


@router.get(
    "",
    response_model=StylesListResponse,
    summary="List available styles",
    description="Get list of all available artistic styles and their status.",
)
async def list_styles() -> StylesListResponse:
    """
    Get list of available artistic styles.
    
    Returns information about all supported styles including:
    - Style name and identifier
    - Availability status (whether LoRA adapter is loaded)
    - Description
    
    Returns:
        StylesListResponse with list of style information
    """
    model_manager = get_model_manager()
    
    # Define style metadata
    style_metadata = {
        ArtStyle.DISNEY: {
            "name": "Disney/Pixar",
            "description": "3D rendered Disney and Pixar animation style",
        },
        ArtStyle.GHIBLI: {
            "name": "Studio Ghibli",
            "description": "Hand-drawn Studio Ghibli anime style",
        },
        ArtStyle.SIMPSONS: {
            "name": "The Simpsons",
            "description": "Classic Simpsons cartoon animation style",
        },
        ArtStyle.DRAGON_BALL: {
            "name": "Dragon Ball Z",
            "description": "Dragon Ball Z anime and manga style by Akira Toriyama",
        },
    }
    
    styles = []
    for style in ArtStyle:
        metadata = style_metadata.get(style, {"name": style.value, "description": ""})
        is_available = model_manager.is_style_available(style)
        
        lora_path = None
        if is_available:
            lora_path = str(model_manager.get_lora_path(style))
        
        style_info = StyleInfo(
            name=metadata["name"],
            identifier=style.value,
            description=metadata["description"],
            available=is_available,
            lora_path=lora_path,
        )
        styles.append(style_info)
    
    return StylesListResponse(styles=styles)


@router.get(
    "/{style}",
    response_model=StyleInfo,
    summary="Get style information",
    description="Get detailed information about a specific artistic style.",
)
async def get_style(style: str) -> StyleInfo:
    """
    Get information about a specific style.
    
    Args:
        style: Style identifier (disney, ghibli, simpsons, dragonball)
        
    Returns:
        StyleInfo with detailed style information
        
    Raises:
        HTTPException: If style is not found
    """
    try:
        art_style = ArtStyle(style.lower())
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail=f"Style not found. Valid styles: {[s.value for s in ArtStyle]}",
        )
    
    model_manager = get_model_manager()
    is_available = model_manager.is_style_available(art_style)
    
    style_metadata = {
        ArtStyle.DISNEY: {
            "name": "Disney/Pixar",
            "description": "3D rendered Disney and Pixar animation style",
        },
        ArtStyle.GHIBLI: {
            "name": "Studio Ghibli",
            "description": "Hand-drawn Studio Ghibli anime style",
        },
        ArtStyle.SIMPSONS: {
            "name": "The Simpsons",
            "description": "Classic Simpsons cartoon animation style",
        },
        ArtStyle.DRAGON_BALL: {
            "name": "Dragon Ball Z",
            "description": "Dragon Ball Z anime and manga style by Akira Toriyama",
        },
    }
    
    metadata = style_metadata.get(
        art_style, {"name": art_style.value, "description": ""}
    )
    
    lora_path = None
    if is_available:
        lora_path = str(model_manager.get_lora_path(art_style))
    
    return StyleInfo(
        name=metadata["name"],
        identifier=art_style.value,
        description=metadata["description"],
        available=is_available,
        lora_path=lora_path,
    )
