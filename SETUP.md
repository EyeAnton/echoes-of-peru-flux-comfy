# Setup Guide - Echoes of Peru API

## System Requirements

### Minimum Requirements
- **OS**: Linux (Ubuntu 20.04+ recommended), macOS, or Windows with WSL2
- **GPU**: NVIDIA GPU with 6GB+ VRAM
- **RAM**: 16GB system RAM
- **Storage**: 20GB free space for models and dependencies
- **Docker**: Docker 20.10+ with GPU support

### Recommended Requirements
- **GPU**: NVIDIA RTX 3080/4080 or better (12GB+ VRAM)
- **RAM**: 32GB system RAM
- **Storage**: SSD with 50GB+ free space
- **CPU**: 8+ cores for optimal performance

## Installation Steps

### 1. Install Prerequisites

#### Ubuntu/Debian
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt update
sudo apt install -y nvidia-docker2
sudo systemctl restart docker
```

#### macOS
```bash
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Note: GPU acceleration not available on macOS
# CPU-only mode will be significantly slower
```

### 2. Verify GPU Setup

```bash
# Test NVIDIA Docker
docker run --rm --gpus all nvidia/cuda:11.0-base-ubuntu20.04 nvidia-smi
```

### 3. Clone and Build

```bash
# Navigate to your project directory
cd /path/to/your/project

# Build the Docker image
docker build -t echoes-peru-api .
```

### 4. Download Model Weights

#### Option A: Environment Variables (Recommended)
```bash
# Set model URLs (replace with your actual URLs)
export FLUX_UNET_URL="https://your-storage/flux1-dev-fp8.safetensors"
export FLUX_T5_URL="https://your-storage/t5xxl_fp8_e4m3fn.safetensors"
export FLUX_CLIP_L_URL="https://your-storage/clip_l.safetensors"
export FLUX_VAE_URL="https://your-storage/ae.sft"
export FLUX_CONTROLNET_URL="https://your-storage/FLUX.1-dev-ControlNet-Union-Pro-2.0-Shakker-Labs.safetensors"

# Run with environment variables
docker run -p 5000:5000 --gpus all \
  -e FLUX_UNET_URL="$FLUX_UNET_URL" \
  -e FLUX_T5_URL="$FLUX_T5_URL" \
  -e FLUX_CLIP_L_URL="$FLUX_CLIP_L_URL" \
  -e FLUX_VAE_URL="$FLUX_VAE_URL" \
  -e FLUX_CONTROLNET_URL="$FLUX_CONTROLNET_URL" \
  echoes-peru-api
```

#### Option B: Pre-download Models
```bash
# Create models directory
mkdir -p models/{unet,clip,vae,controlnet}

# Download models to appropriate directories
# (Replace URLs with your actual model sources)
wget -O models/unet/flux1-dev-fp8.safetensors "YOUR_UNET_URL"
wget -O models/clip/t5xxl_fp8_e4m3fn.safetensors "YOUR_T5_URL"
wget -O models/clip/clip_l.safetensors "YOUR_CLIP_L_URL"
wget -O models/vae/ae.sft "YOUR_VAE_URL"
wget -O models/controlnet/FLUX.1-dev-ControlNet-Union-Pro-2.0-Shakker-Labs.safetensors "YOUR_CONTROLNET_URL"

# Mount models directory
docker run -p 5000:5000 --gpus all \
  -v $(pwd)/models:/app/ComfyUI/models \
  echoes-peru-api
```

### 5. Run the API

```bash
# Basic run
docker run -p 5000:5000 --gpus all echoes-peru-api

# With custom port
docker run -p 8080:5000 --gpus all echoes-peru-api

# With persistent storage
docker run -p 5000:5000 --gpus all \
  -v $(pwd)/output:/app/ComfyUI/output \
  echoes-peru-api
```

### 6. Verify Installation

```bash
# Check API health
curl http://localhost:5000/docs

# Test image generation
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"key": "style", "width": 512, "height": 512, "steps": 10}'
```

## Configuration Options

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `FLUX_UNET_URL` | URL to FLUX UNET model | Yes* |
| `FLUX_T5_URL` | URL to T5 text encoder | Yes* |
| `FLUX_CLIP_L_URL` | URL to CLIP-L model | Yes* |
| `FLUX_VAE_URL` | URL to VAE model | Yes* |
| `FLUX_CONTROLNET_URL` | URL to ControlNet model | Yes* |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | No |
| `COMFY_PORT` | ComfyUI internal port | No |

*Required unless models are pre-installed in the Docker image

### Docker Compose Setup

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  echoes-peru-api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLUX_UNET_URL=${FLUX_UNET_URL}
      - FLUX_T5_URL=${FLUX_T5_URL}
      - FLUX_CLIP_L_URL=${FLUX_CLIP_L_URL}
      - FLUX_VAE_URL=${FLUX_VAE_URL}
      - FLUX_CONTROLNET_URL=${FLUX_CONTROLNET_URL}
    volumes:
      - ./output:/app/ComfyUI/output
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

Run with:
```bash
docker-compose up -d
```

## Development Setup

### Local Development

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install ComfyUI dependencies
cd ComfyUI
pip install -r requirements.txt

# Run locally
python predictor.py
```

### Custom Workflows

1. Edit `workflows/Echoes_of_Peru_v2_api.json`
2. Modify node parameters as needed
3. Test with ComfyUI interface first
4. Rebuild Docker image

### Custom Prompts

1. Edit `prompts/prompts.json`
2. Add new prompt keys
3. Use new keys in API calls

## Troubleshooting

### Common Issues

**Docker build fails**
```bash
# Clear Docker cache
docker system prune -a

# Rebuild with no cache
docker build --no-cache -t echoes-peru-api .
```

**GPU not detected**
```bash
# Check NVIDIA drivers
nvidia-smi

# Verify Docker GPU support
docker run --rm --gpus all nvidia/cuda:11.0-base-ubuntu20.04 nvidia-smi
```

**Out of memory**
```bash
# Reduce image size or use CPU fallback
docker run -p 5000:5000 echoes-peru-api  # No --gpus flag for CPU mode
```

**Models not downloading**
- Check internet connectivity
- Verify URLs are accessible
- Ensure sufficient disk space
- Check environment variables are set correctly

### Performance Optimization

```bash
# Monitor GPU usage
nvidia-smi -l 1

# Monitor container resources
docker stats echoes-peru-api

# Check API logs
docker logs echoes-peru-api
```

## Production Deployment

### Using Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml echoes-peru
```

### Using Kubernetes

Create `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: echoes-peru-api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: echoes-peru-api
  template:
    metadata:
      labels:
        app: echoes-peru-api
    spec:
      containers:
      - name: api
        image: echoes-peru-api
        ports:
        - containerPort: 5000
        env:
        - name: FLUX_UNET_URL
          value: "your-model-url"
        resources:
          limits:
            nvidia.com/gpu: 1
---
apiVersion: v1
kind: Service
metadata:
  name: echoes-peru-service
spec:
  selector:
    app: echoes-peru-api
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

Deploy:
```bash
kubectl apply -f k8s-deployment.yaml
```

## Next Steps

1. Read the [API Guide](./CURSOR_API_GUIDE.md) for detailed usage
2. Test with sample requests
3. Integrate with your application
4. Monitor performance and optimize as needed

---

*Setup complete! Your Echoes of Peru API is ready to generate stunning images.*