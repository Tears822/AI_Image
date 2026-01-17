# Personalized AI Image Generation Backend

A production-ready, on-premise AI image generation backend system for transforming photos into multiple artistic styles using Stable Diffusion with LoRA adapters.

## Features

- 🎨 **Multiple Artistic Styles**: Disney/Pixar, Studio Ghibli, The Simpsons, Dragon Ball Z
- 🚀 **High Performance**: Optimized for RTX 3060 (12GB VRAM) with memory-efficient inference
- 📈 **Production Ready**: Enterprise-grade code structure with proper error handling and logging
- 🔧 **Extensible**: Easy to add new styles with LoRA adapter training
- 💰 **Zero Per-Image Cost**: On-premise deployment, no API costs
- 📝 **Type Safe**: Full type hints and Pydantic validation

## Project Structure

```
personalized_ai_backend/
├── app/
│   ├── api/                    # API routes and endpoints
│   │   └── v1/
│   │       └── routers/        # Route handlers (image, styles)
│   ├── core/                   # Core application components
│   │   ├── config.py          # Configuration management
│   │   └── logging.py         # Logging setup
│   ├── models/                 # Model management
│   │   └── model_manager.py   # Model loading and LoRA switching
│   ├── schemas/                # Pydantic schemas
│   │   └── image.py           # Request/response models
│   ├── services/               # Business logic
│   │   └── image_service.py   # Image generation service
│   └── main.py                 # FastAPI application entry point
├── models/
│   └── lora/                   # LoRA adapters (one per style)
├── tests/                      # Test suite
├── logs/                       # Application logs
├── config/                     # Configuration files
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Prerequisites

- **Python**: 3.10 or higher
- **GPU**: NVIDIA GPU with CUDA support (RTX 3060 recommended minimum)
- **VRAM**: 12GB+ recommended for optimal performance
- **CUDA**: CUDA 11.8+ installed
- **OS**: Windows, Linux, or macOS

## Installation

### 1. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install PyTorch with CUDA support
# Visit https://pytorch.org/get-started/locally/ for your specific setup
# Example for CUDA 11.8:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# Key settings:
# - BASE_MODEL_ID: Model to use (default: runwayml/stable-diffusion-v1-5)
# - DEVICE: cuda or cpu
# - TORCH_DTYPE: float16 or float32
```

### 4. Prepare LoRA Models

Place trained LoRA adapters in `models/lora/<style_name>/` directory:
- `models/lora/disney/adapter_model.safetensors`
- `models/lora/ghibli/adapter_model.safetensors`
- `models/lora/simpsons/adapter_model.safetensors`
- `models/lora/dragonball/adapter_model.safetensors`

## Usage

### Development Server

```bash
# Run development server with auto-reload
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Server

```bash
# Run with multiple workers
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

### API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Generate Image

```bash
POST /api/v1/images/generate

# Form data:
- image: Image file (jpg, png, webp)
- style: disney | ghibli | simpsons | dragonball
- prompt: (optional) Custom prompt
- guidance_scale: (optional, default: 7.5)
- num_inference_steps: (optional, default: 50)
- strength: (optional, default: 0.7)
- seed: (optional) Random seed
```

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/v1/images/generate" \
  -F "image=@photo.jpg" \
  -F "style=disney" \
  -F "guidance_scale=7.5" \
  -F "num_inference_steps=50"
```

### List Available Styles

```bash
GET /api/v1/styles
```

### Get Style Information

```bash
GET /api/v1/styles/{style}
```

## Configuration

Key configuration options in `.env`:

```env
# Model Configuration
BASE_MODEL_ID=runwayml/stable-diffusion-v1-5  # Base Stable Diffusion model
TORCH_DTYPE=float16                            # Use float16 for speed/memory
DEVICE=cuda                                    # cuda or cpu

# Quality Settings
DEFAULT_NUM_INFERENCE_STEPS=50                # More steps = better quality (slower)
DEFAULT_GUIDANCE_SCALE=7.5                    # Style adherence (1-20)
DEFAULT_STRENGTH=0.7                          # Transformation strength (0-1)

# Memory Optimization
ENABLE_ATTENTION_SLICING=True                 # Reduce VRAM usage
ENABLE_VAE_SLICING=True                       # Reduce VRAM usage
USE_XFORMERS=True                             # Speed up with less memory
```

## Model Quality Recommendations

For best image quality:

1. **Use high-quality base model**:
   - `runwayml/stable-diffusion-v1-5` (balanced quality/performance)
   - `stabilityai/stable-diffusion-2-1` (better quality, needs more VRAM)

2. **Inference parameters**:
   - `num_inference_steps`: 50-100 (more = better quality)
   - `guidance_scale`: 7-12 (higher = more style adherence)
   - `strength`: 0.6-0.8 (balance between original and transformed)

3. **LoRA training quality**:
   - Use high-quality reference images (512x512+)
   - Train with 500-1000 steps minimum
   - Use proper regularization images

## Development

### Code Quality

```bash
# Format code
black app/

# Sort imports
isort app/

# Type checking
mypy app/

# Linting
ruff check app/
```

### Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html
```

## Architecture

The application follows a clean, layered architecture:

- **API Layer** (`app/api/`): FastAPI routes and request handling
- **Service Layer** (`app/services/`): Business logic and orchestration
- **Model Layer** (`app/models/`): Model management and inference
- **Core** (`app/core/`): Configuration, logging, utilities

## Performance

Expected performance on RTX 3060 (12GB VRAM):

- **Model Loading**: ~10-15 seconds (first time, then cached)
- **Image Generation**: ~5-15 seconds per image (512x512, 50 steps)
- **Memory Usage**: ~8-10GB VRAM during inference

## Troubleshooting

### CUDA Out of Memory

- Reduce `image_size` (default: 512)
- Enable `ENABLE_ATTENTION_SLICING=True`
- Enable `ENABLE_VAE_SLICING=True`
- Reduce `num_inference_steps`
- Use `TORCH_DTYPE=float16`

### Slow Generation

- Ensure `USE_XFORMERS=True` (if installed)
- Use `TORCH_DTYPE=float16`
- Reduce `num_inference_steps` (minimum quality: 30 steps)
- Ensure GPU is being used (check logs)

### LoRA Not Loading

- Verify LoRA files are in correct directory structure
- Check file format (`.safetensors` or `.bin`)
- Review logs for specific error messages

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please refer to the project documentation or contact the development team.
