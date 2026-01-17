# Personalized Artistic Image Generation - Project Architecture

## Executive Summary

This document outlines the technical solution for building an on-premise AI image generation system capable of transforming photos into multiple artistic styles (Disney/Pixar, Studio Ghibli, The Simpsons, Dragon Ball).

## Recommended Solution: Stable Diffusion + LoRA Adapters

### Why This Approach?

1. **Cost-Effective**: Once hardware is purchased, zero per-image costs
2. **High Quality**: Stable Diffusion can match ChatGPT/DALL-E quality with proper fine-tuning
3. **Extensible**: LoRA adapters allow adding new styles without retraining base model
4. **On-Premise**: Full control, no API dependencies
5. **Memory Efficient**: LoRA adapters (~50-200MB each) vs full model copies (4GB each)

### Technology Stack

- **Base Model**: Stable Diffusion 1.5 or 2.1 (proven, well-supported)
- **Fine-Tuning**: LoRA (Low-Rank Adaptation) for style-specific training
- **Inference Framework**: Hugging Face Diffusers (stable, mature)
- **API**: FastAPI (high performance, async support)
- **Training**: PEFT library with LoRA, accelerate for optimization
- **Hardware**: RTX 3060 (12GB VRAM) - sufficient for inference and training

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Client/User Interface                    │
│              (Web UI / API Client / Mobile App)              │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Server                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Style Router │  │ Image Upload │  │ Batch Process│     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Model Manager / Style Router                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Base SD Model (loaded once, ~4GB VRAM)             │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Disney   │ │ Ghibli   │ │ Simpsons │ │DragonBall│     │
│  │ LoRA     │ │ LoRA     │ │ LoRA     │ │ LoRA     │     │
│  │ ~100MB   │ │ ~100MB   │ │ ~100MB   │ │ ~100MB   │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
personalized_ai_images/
├── models/
│   ├── base/              # Base Stable Diffusion model cache
│   ├── lora/              # LoRA adapters for each style
│   │   ├── disney/
│   │   ├── ghibli/
│   │   ├── simpsons/
│   │   └── dragonball/
│   └── trained/           # Fully trained models (backup)
├── training/
│   ├── datasets/          # Training images organized by style
│   │   ├── disney/
│   │   ├── ghibli/
│   │   ├── simpsons/
│   │   └── dragonball/
│   ├── scripts/
│   │   ├── train_lora.py  # Main training script
│   │   ├── prepare_data.py
│   │   └── evaluate_model.py
│   └── configs/           # Training configurations per style
├── inference/
│   ├── api/               # FastAPI server
│   │   ├── main.py
│   │   ├── routers/
│   │   └── models.py
│   ├── engine/            # Model loading and inference
│   │   ├── model_manager.py
│   │   └── pipeline.py
│   └── webui/             # Optional Gradio UI
├── docs/
│   ├── TRAINING_GUIDE.md
│   ├── DEPLOYMENT.md
│   └── API_DOCUMENTATION.md
├── tests/
└── requirements.txt
```

## Training Strategy

### Phase 1: Data Collection (Week 1-2)
- Collect 100-200 high-quality reference images per style
- Sources: Official screenshots, high-res promotional images
- Categories: Characters (70%), Backgrounds (20%), Objects (10%)
- Preprocessing: Resize to 512x512, center crop, normalize

### Phase 2: Model Training (Week 2-4)
For each style:
1. **Base Model**: Load Stable Diffusion 1.5
2. **LoRA Training**:
   - Rank: 16-32 (quality vs efficiency tradeoff)
   - Alpha: 16-32 (usually equals rank)
   - Steps: 500-1000 (depends on dataset size)
   - Learning Rate: 1e-4 to 1e-5
   - Batch Size: 1-2 (RTX 3060 can handle)
3. **Optimization**:
   - Use gradient checkpointing
   - Mixed precision (fp16)
   - xFormers for memory efficiency

### Phase 3: Quality Validation (Week 4-5)
- Generate test images with various prompts
- Compare against ChatGPT outputs
- Iterate on prompts and model parameters
- Fine-tune if needed

## Inference Pipeline

1. **Request**: User uploads photo + selects style
2. **Preprocessing**: Resize image, convert to RGB, normalize
3. **Model Loading**: Base SD + selected LoRA adapter (if not already loaded)
4. **Generation**:
   - Image-to-image pipeline (better for personalization)
   - Strength: 0.6-0.8 (balance between original and transformation)
   - Steps: 30-50 (quality vs speed)
   - Guidance Scale: 7-12 (style adherence)
5. **Postprocessing**: Upscale if needed, return result

## Quality Optimization Techniques

1. **Prompt Engineering**:
   - Style-specific trigger words
   - Negative prompts for artifacts
   - Quality boosters ("8k", "detailed", "high quality")

2. **Inference Parameters**:
   - Higher step counts (50+)
   - CFG scale tuning per style
   - Scheduler selection (DPMSolver, Euler Ancestral)

3. **Upscaling** (Optional):
   - Real-ESRGAN for 2x-4x upscale
   - Improves final quality

## Hardware Requirements

### Minimum (Current Spec)
- **GPU**: RTX 3060 (12GB VRAM) ✅
- **CPU**: AMD Ryzen 9 / Intel i7 10th Gen+ ✅
- **RAM**: 32GB ✅
- **Storage**: 100GB+ SSD for models

### Recommendations for Production
- **GPU**: RTX 4060 Ti (16GB) or better for faster inference
- **VRAM**: 12GB is sufficient, 16GB+ allows larger batch sizes
- **Storage**: SSD recommended for model loading speed

## Training Time Estimates (RTX 3060)

- **Per Style**: 4-8 hours (500 steps, 150 images)
- **All 4 Styles**: 16-32 hours total
- **Iterations/Refinements**: +50% time for quality optimization

## Inference Performance

- **Single Image**: 5-15 seconds (512x512, 30-50 steps)
- **Batch Size**: 1-2 images at a time (VRAM limited)
- **Concurrent Requests**: Queue system recommended

## Alternative Approaches Considered

### 1. Full DreamBooth (Rejected)
- ❌ Requires 4GB VRAM per style
- ❌ Cannot load multiple styles simultaneously
- ❌ Less flexible for adding new styles

### 2. Style Transfer (Rejected)
- ❌ Lower quality for artistic styles
- ❌ Less control over output
- ❌ Harder to achieve style-specific characteristics

### 3. Cloud APIs (Rejected)
- ❌ Per-image costs too high
- ❌ Client requirement: on-premise only

## Next Steps

1. Set up development environment
2. Create project structure
3. Implement base model loading system
4. Build training pipeline for LoRA
5. Create API for inference
6. Document training process
7. Test with one style first, then expand

## Success Metrics

- **Quality**: Generated images match ChatGPT quality (subjective but critical)
- **Speed**: <15 seconds per image generation
- **Cost**: Zero per-image cost (only electricity)
- **Extensibility**: Can add new style in <1 week (data collection + training)
