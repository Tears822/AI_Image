"""Check if all required dependencies are installed."""

import sys

REQUIRED_PACKAGES = {
    "torch": "PyTorch",
    "torchvision": "TorchVision",
    "diffusers": "Diffusers",
    "transformers": "Transformers",
    "accelerate": "Accelerate",
    "peft": "PEFT",
    "fastapi": "FastAPI",
    "uvicorn": "Uvicorn",
    "pydantic": "Pydantic",
    "loguru": "Loguru",
    "PIL": "Pillow",
    "numpy": "NumPy",
}

print("=" * 60)
print("Checking Dependencies")
print("=" * 60)
print()

missing = []
installed = []

for module_name, display_name in REQUIRED_PACKAGES.items():
    try:
        module = __import__(module_name)
        version = getattr(module, "__version__", "unknown")
        print(f"[OK] {display_name:20} - Version: {version}")
        installed.append(display_name)
    except ImportError:
        print(f"[MISSING] {display_name:20} - NOT INSTALLED")
        missing.append(display_name)
    except Exception as e:
        print(f"[ERROR] {display_name:20} - Error: {e}")
        missing.append(display_name)

print()
print("=" * 60)

if missing:
    print(f"[WARN] {len(missing)} package(s) missing:")
    for pkg in missing:
        print(f"  - {pkg}")
    print()
    print("Install missing packages:")
    print("  pip install -r requirements.txt")
else:
    print("[OK] All required packages are installed!")

print("=" * 60)

# Check CUDA separately
try:
    import torch
    print()
    print("PyTorch CUDA Check:")
    print(f"  CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"  GPU: {torch.cuda.get_device_name(0)}")
        print(f"  CUDA Version: {torch.version.cuda}")
        print(f"  GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    else:
        print("  [WARN] CUDA not available - GPU acceleration disabled")
except ImportError:
    print("  PyTorch not installed - cannot check CUDA")

print("=" * 60)
