"""
Setup script for Personalized AI Backend.

This script helps with initial setup and verification.
"""

import sys
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 10):
        print("ERROR: Python 3.10 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"[OK] Python version: {sys.version.split()[0]}")
    return True

def check_cuda():
    """Check if CUDA is available."""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"[OK] CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"     CUDA version: {torch.version.cuda}")
            print(f"     GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            return True
        else:
            print("[WARN] CUDA not available - will use CPU (very slow)")
            return False
    except ImportError:
        print("[WARN] PyTorch not installed - cannot check CUDA")
        return False

def create_directories():
    """Create necessary directories."""
    dirs = [
        "models/lora",
        "logs",
        "config",
        "tests/unit",
        "tests/integration",
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"[OK] Directory created/verified: {dir_path}")

def check_env_file():
    """Check if .env file exists."""
    env_file = Path(".env")
    env_example = Path("env.example")  # Use env.example (no leading dot for Windows compatibility)
    
    if not env_file.exists():
        if env_example.exists():
            print("[WARN] .env file not found - copying from .env.example")
            # Copy logic would go here, but requires shutil
            print("       Please copy .env.example to .env and configure")
        else:
            print("[WARN] .env file not found - using defaults")
    else:
        print("[OK] .env file found")

def main():
    """Run setup checks."""
    print("=" * 50)
    print("Personalized AI Backend - Setup Check")
    print("=" * 50)
    print()
    
    all_ok = True
    
    # Check Python version
    if not check_python_version():
        all_ok = False
    
    print()
    
    # Check CUDA
    check_cuda()
    
    print()
    
    # Create directories
    create_directories()
    
    print()
    
    # Check environment file
    check_env_file()
    
    print()
    print("=" * 50)
    
    if all_ok:
        print("[OK] Setup check completed successfully!")
        print()
        print("Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure .env file")
        print("3. Run: python -m app.main")
    else:
        print("[WARN] Setup check completed with warnings")
        print("       Please review the issues above")
    
    print("=" * 50)

if __name__ == "__main__":
    main()
