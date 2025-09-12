FROM nvidia/cuda:12.1.0-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git wget curl ca-certificates libglib2.0-0 libgl1 libgoogle-perftools4 && \
    rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y python3 python3-pip && rm -rf /var/lib/apt/lists/*
RUN python3 -m pip install --upgrade pip

RUN pip install --extra-index-url https://download.pytorch.org/whl/cu121 \
    torch==2.3.1 torchvision==0.18.1

RUN pip install \
    fastapi uvicorn requests pydantic pillow numpy tqdm safetensors \
    einops sentencepiece regex

WORKDIR /app
RUN git clone https://github.com/comfyanonymous/ComfyUI.git
WORKDIR /app/ComfyUI
RUN pip install -r requirements.txt || true

WORKDIR /app
COPY predictor.py predictor.py
COPY replicate.yaml replicate.yaml
COPY workflows workflows
COPY prompts prompts

RUN mkdir -p /app/ComfyUI/models/unet \
             /app/ComfyUI/models/clip \
             /app/ComfyUI/models/vae \
             /app/ComfyUI/models/controlnet

EXPOSE 8188
CMD ["python3", "predictor.py"]
