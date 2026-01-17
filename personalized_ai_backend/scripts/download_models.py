"""
Script to download Stable Diffusion base model and pre-trained LoRA adapters.

This script helps download models needed for the backend:
1. Base Stable Diffusion model (cached on first use, or pre-download)
2. Pre-trained LoRA adapters from Hugging Face
"""

import argparse
import sys
from pathlib import Path

try:
    from huggingface_hub import snapshot_download, hf_hub_download
    from huggingface_hub.utils import HfHubHTTPError
except ImportError:
    print("ERROR: huggingface_hub not installed")
    print("Install it with: pip install huggingface-hub")
    sys.exit(1)


def download_base_model(model_id: str = "runwayml/stable-diffusion-v1-5") -> None:
    """
    Download base Stable Diffusion model.
    
    Note: This will download on first use anyway, but pre-downloading
    allows you to verify it's available.
    
    Args:
        model_id: Hugging Face model ID
    """
    print(f"\n{'='*60}")
    print(f"Downloading Base Model: {model_id}")
    print(f"{'='*60}")
    
    try:
        # This will download the model to cache
        # Location: ~/.cache/huggingface/hub/models--<model-id>/
        print("Note: Base model will download automatically on first use.")
        print("This pre-download verifies it's accessible.")
        print(f"\nModel will be cached in Hugging Face cache directory.")
        print("Downloading...")
        
        # Try to download a small file to verify access
        hf_hub_download(
            repo_id=model_id,
            filename="model_index.json",
            local_files_only=False,
        )
        
        print(f"[OK] Base model '{model_id}' is accessible!")
        print("     It will download automatically on first use.")
        
    except Exception as e:
        print(f"[WARN] Could not verify base model: {e}")
        print("       It will still download automatically on first use.")


def download_lora(
    repo_id: str,
    style_name: str,
    output_dir: Path = Path("models/lora"),
) -> bool:
    """
    Download a LoRA adapter from Hugging Face.
    
    Args:
        repo_id: Hugging Face repository ID (e.g., "username/model-name")
        style_name: Style name (disney, ghibli, etc.)
        output_dir: Base directory for LoRA adapters
        
    Returns:
        True if successful, False otherwise
    """
    style_dir = output_dir / style_name
    style_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"Downloading LoRA: {repo_id}")
    print(f"Style: {style_name}")
    print(f"Output: {style_dir}")
    print(f"{'='*60}")
    
    try:
        # Download the LoRA adapter
        print(f"Downloading from Hugging Face...")
        snapshot_download(
            repo_id=repo_id,
            local_dir=str(style_dir),
            local_dir_use_symlinks=False,
        )
        
        print(f"[OK] LoRA downloaded successfully!")
        print(f"     Location: {style_dir}")
        
        # List downloaded files
        files = list(style_dir.glob("*"))
        if files:
            print(f"\nDownloaded files:")
            for f in files:
                size = f.stat().st_size / (1024 * 1024)  # MB
                print(f"  - {f.name} ({size:.2f} MB)")
        
        return True
        
    except HfHubHTTPError as e:
        print(f"[ERROR] Could not download LoRA: {e}")
        print(f"        Repository might not exist or be private.")
        return False
    except Exception as e:
        print(f"[ERROR] Failed to download LoRA: {e}")
        return False


def main():
    """Main function to download models."""
    parser = argparse.ArgumentParser(
        description="Download models for Personalized AI Backend"
    )
    parser.add_argument(
        "--base-model",
        default="runwayml/stable-diffusion-v1-5",
        help="Base Stable Diffusion model ID (default: runwayml/stable-diffusion-v1-5)",
    )
    parser.add_argument(
        "--lora",
        nargs=2,
        metavar=("REPO_ID", "STYLE_NAME"),
        action="append",
        help="Download LoRA adapter: --lora repo_id style_name (can be used multiple times)",
    )
    parser.add_argument(
        "--all-pre-trained",
        action="store_true",
        help="Download all known pre-trained LoRAs (if available)",
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Personalized AI Backend - Model Download Script")
    print("=" * 60)
    
    # Download base model
    if args.base_model:
        download_base_model(args.base_model)
    
    # Download LoRAs
    if args.lora:
        print(f"\n{'='*60}")
        print("Downloading LoRA Adapters")
        print(f"{'='*60}")
        
        success_count = 0
        for repo_id, style_name in args.lora:
            if download_lora(repo_id, style_name):
                success_count += 1
        
        print(f"\n{'='*60}")
        print(f"Downloaded {success_count}/{len(args.lora)} LoRA adapters")
        print(f"{'='*60}")
    
    if args.all_pre_trained:
        print("\n[INFO] Pre-trained LoRA repositories (you need to find specific ones):")
        print("  Disney: Search 'disney lora' or 'pixar lora' on Hugging Face")
        print("  Ghibli: Search 'ghibli lora' or 'studio ghibli lora'")
        print("  Simpsons: Search 'simpsons lora' or 'cartoon lora'")
        print("  Dragon Ball: Search 'dragon ball lora' or 'anime lora'")
        print("\nExample usage:")
        print("  python scripts/download_models.py --lora lavaman131/cartoonify disney")
    
    if not args.lora and not args.all_pre_trained:
        print("\n[INFO] Usage examples:")
        print("\n1. Download a specific LoRA:")
        print("   python scripts/download_models.py --lora lavaman131/cartoonify disney")
        print("\n2. Download multiple LoRAs:")
        print("   python scripts/download_models.py \\")
        print("     --lora repo1 disney \\")
        print("     --lora repo2 ghibli")
        print("\n3. Pre-download base model:")
        print("   python scripts/download_models.py --base-model runwayml/stable-diffusion-v1-5")


if __name__ == "__main__":
    main()
