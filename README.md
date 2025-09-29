# Echoes of Peru - FLUX ComfyUI API

A powerful API for generating photorealistic images with Andean adventure aesthetics using FLUX models and ComfyUI.

## 🚀 Quick Start

```bash
# Clone and build
docker build -t echoes-peru-api .

# Run the API
docker run -p 5000:5000 --gpus all echoes-peru-api
```

## 📖 Documentation

For complete API documentation, see [CURSOR_API_GUIDE.md](./CURSOR_API_GUIDE.md)

## 🎯 Key Features

- **Photorealistic Image Generation**: High-quality images using FLUX models
- **Andean Adventure Theme**: Specialized prompts for archaeological and adventure content
- **Flexible Parameters**: Control dimensions, steps, guidance, and more
- **ControlNet Support**: Enhanced image control and composition
- **RESTful API**: Easy integration with any application

## 🔧 Basic Usage

```python
import requests

response = requests.post('http://localhost:5000/predict', json={
    "key": "title_img",
    "width": 1920,
    "height": 1080,
    "steps": 25
})

print(response.json()["files"])
```

## 📋 Available Prompts

- `style` - Base photorealistic Andean adventure style
- `title_img` - Title scene with linguist and treasure hunter
- `scene_01_a` - Sacred Valley mountain path at dawn

## 🔗 API Endpoint

**POST** `/predict`

Generate images based on predefined prompts and parameters.

## 💡 Need Help?

Check the [full documentation](./CURSOR_API_GUIDE.md) for:
- Detailed API reference
- Code examples in multiple languages
- Troubleshooting guide
- Advanced configuration options

## 🏗️ Architecture

- **FastAPI**: Modern Python web framework
- **ComfyUI**: Node-based image generation workflow
- **FLUX Models**: State-of-the-art diffusion models
- **Docker**: Containerized deployment

---

*Ready to create stunning Andean adventure visuals? Start with the [API Guide](./CURSOR_API_GUIDE.md)!*