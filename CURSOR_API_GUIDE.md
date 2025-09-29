# Cursor App API Guide

## Overview

This Cursor app provides a powerful API for generating photorealistic images using FLUX models through ComfyUI. The app specializes in creating images with an Andean adventure aesthetic, perfect for storytelling and visual content creation.

## Table of Contents

1. [Quick Start](#quick-start)
2. [API Endpoints](#api-endpoints)
3. [Request Parameters](#request-parameters)
4. [Response Format](#response-format)
5. [Usage Examples](#usage-examples)
6. [Environment Setup](#environment-setup)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Configuration](#advanced-configuration)

## Quick Start

### Prerequisites

- Docker installed on your system
- NVIDIA GPU with CUDA support (recommended)
- At least 8GB of VRAM for optimal performance

### Running the API

```bash
# Build the Docker image
docker build -t cursor-flux-api .

# Run the container
docker run -p 5000:5000 --gpus all cursor-flux-api
```

The API will be available at `http://localhost:5000`

## API Endpoints

### POST /predict

Generate images based on predefined prompts and styles.

**URL:** `http://localhost:5000/predict`

**Method:** `POST`

**Content-Type:** `application/json`

## Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `key` | string | Yes | - | The prompt key to use from prompts.json (e.g., "title_img", "scene_01_a") |
| `width` | integer | No | 1024 | Image width in pixels |
| `height` | integer | No | 1024 | Image height in pixels |
| `steps` | integer | No | 20 | Number of diffusion steps (more steps = higher quality, longer generation time) |
| `guidance` | float | No | 3.5 | Guidance scale (higher values = more adherence to prompt) |
| `seed` | integer | No | random | Random seed for reproducible results |
| `use_controlnet` | boolean | No | true | Whether to use ControlNet for additional image control |
| `prompts_text_override` | string | No | null | Override the entire prompts text instead of using prompts.json |

### Available Prompt Keys

Based on your `prompts.json` file, the following keys are available:

- `style` - Base photorealistic style with Andean adventure aesthetic
- `title_img` - Title image with linguist and treasure hunter at carved doorway
- `scene_01_a` - Sacred Valley mountain path at dawn

## Response Format

```json
{
  "files": [
    "/app/ComfyUI/output/filename1.png",
    "/app/ComfyUI/output/filename2.png"
  ]
}
```

The response contains an array of file paths to the generated images.

## Usage Examples

### Basic Image Generation

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "key": "title_img",
    "width": 1920,
    "height": 1080,
    "steps": 25,
    "guidance": 4.0
  }'
```

### Python Example

```python
import requests
import json

# API endpoint
url = "http://localhost:5000/predict"

# Request payload
payload = {
    "key": "title_img",
    "width": 1920,
    "height": 1080,
    "steps": 25,
    "guidance": 4.0,
    "seed": 42  # For reproducible results
}

# Make the request
response = requests.post(url, json=payload)

if response.status_code == 200:
    result = response.json()
    print("Generated images:")
    for file_path in result["files"]:
        print(f"  - {file_path}")
else:
    print(f"Error: {response.status_code}")
    print(response.text)
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

async function generateImage() {
    try {
        const response = await axios.post('http://localhost:5000/predict', {
            key: 'scene_01_a',
            width: 1024,
            height: 1024,
            steps: 20,
            guidance: 3.5,
            use_controlnet: true
        });

        console.log('Generated images:', response.data.files);
        return response.data.files;
    } catch (error) {
        console.error('Error generating image:', error.response?.data || error.message);
    }
}

generateImage();
```

### Custom Prompt Override

```python
import requests

# Use custom prompt instead of predefined ones
custom_prompt = """
<style>Photorealistic mountain landscape with dramatic lighting</style>
<custom_scene>A majestic Andean peak at sunset, with golden light cascading over snow-capped ridges. Ancient stone ruins visible in the foreground, covered in moss and vines.</custom_scene>
"""

payload = {
    "key": "custom_scene",
    "prompts_text_override": custom_prompt,
    "width": 1920,
    "height": 1080,
    "steps": 30,
    "guidance": 5.0
}

response = requests.post("http://localhost:5000/predict", json=payload)
```

## Environment Setup

### Required Model Weights

The API requires several FLUX model weights. You can provide them via environment variables:

```bash
export FLUX_UNET_URL="https://your-storage/flux1-dev-fp8.safetensors"
export FLUX_T5_URL="https://your-storage/t5xxl_fp8_e4m3fn.safetensors"
export FLUX_CLIP_L_URL="https://your-storage/clip_l.safetensors"
export FLUX_VAE_URL="https://your-storage/ae.sft"
export FLUX_CONTROLNET_URL="https://your-storage/FLUX.1-dev-ControlNet-Union-Pro-2.0-Shakker-Labs.safetensors"
```

### Docker Environment Variables

```bash
docker run -p 5000:5000 --gpus all \
  -e FLUX_UNET_URL="https://your-storage/flux1-dev-fp8.safetensors" \
  -e FLUX_T5_URL="https://your-storage/t5xxl_fp8_e4m3fn.safetensors" \
  -e FLUX_CLIP_L_URL="https://your-storage/clip_l.safetensors" \
  -e FLUX_VAE_URL="https://your-storage/ae.sft" \
  -e FLUX_CONTROLNET_URL="https://your-storage/FLUX.1-dev-ControlNet-Union-Pro-2.0-Shakker-Labs.safetensors" \
  cursor-flux-api
```

## Troubleshooting

### Common Issues

1. **API not starting**
   - Check if ComfyUI dependencies are installed
   - Verify GPU drivers and CUDA installation
   - Ensure all model weights are downloaded

2. **Out of memory errors**
   - Reduce image dimensions (width/height)
   - Decrease the number of steps
   - Close other GPU-intensive applications

3. **Slow generation times**
   - Use fewer diffusion steps (10-20 for testing)
   - Reduce image resolution
   - Ensure GPU is being used (not CPU fallback)

4. **Model weights not found**
   - Verify environment variables are set correctly
   - Check network connectivity for downloads
   - Ensure sufficient disk space

### Debug Mode

Run the API with debug logging:

```bash
# Set log level to debug
export LOG_LEVEL=DEBUG
python3 predictor.py
```

### Health Check

Check if the API is running:

```bash
curl -X GET http://localhost:5000/docs
```

This will show the FastAPI documentation interface.

## Advanced Configuration

### Custom Workflows

You can modify the ComfyUI workflow by editing `/workspace/workflows/Echoes_of_Peru_v2_api.json`. This file contains the complete node graph for image generation.

### Adding New Prompts

Edit `/workspace/prompts/prompts.json` to add new prompt keys:

```json
{
  "style": "<style>Your base style description</style>",
  "your_new_key": "<your_new_key>Your detailed prompt description</your_new_key>"
}
```

### Performance Optimization

1. **Batch Processing**: Process multiple images in sequence to amortize model loading time
2. **Model Caching**: Keep models loaded in memory between requests
3. **Resolution Optimization**: Use appropriate resolutions for your use case
4. **Step Count**: Balance quality vs. speed with step count selection

### Integration Examples

#### Web Application Integration

```html
<!DOCTYPE html>
<html>
<head>
    <title>Image Generator</title>
</head>
<body>
    <form id="imageForm">
        <select id="promptKey">
            <option value="title_img">Title Image</option>
            <option value="scene_01_a">Scene 01 A</option>
        </select>
        <input type="number" id="width" placeholder="Width" value="1024">
        <input type="number" id="height" placeholder="Height" value="1024">
        <button type="submit">Generate</button>
    </form>

    <div id="result"></div>

    <script>
        document.getElementById('imageForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const payload = {
                key: document.getElementById('promptKey').value,
                width: parseInt(document.getElementById('width').value),
                height: parseInt(document.getElementById('height').value)
            };

            try {
                const response = await fetch('http://localhost:5000/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                const result = await response.json();
                document.getElementById('result').innerHTML = 
                    result.files.map(file => `<img src="${file}" alt="Generated">`).join('');
            } catch (error) {
                console.error('Error:', error);
            }
        });
    </script>
</body>
</html>
```

## API Limits and Best Practices

1. **Rate Limiting**: Implement client-side rate limiting to avoid overwhelming the API
2. **Timeout Handling**: Set appropriate timeouts (image generation can take 30-120 seconds)
3. **Error Handling**: Always handle HTTP errors and API exceptions
4. **Resource Management**: Monitor GPU memory usage and implement queuing for high-volume usage

## Support and Development

For issues, feature requests, or contributions, refer to your project's repository or documentation system.

---

*This guide covers the essential aspects of using your Cursor app API. For more advanced usage and customization, refer to the ComfyUI and FLUX model documentation.*