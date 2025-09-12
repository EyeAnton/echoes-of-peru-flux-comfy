import os
import json
import re
import time
import threading
from typing import Dict, Any, List, Optional

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

COMFY_DIR = "/app/ComfyUI"
COMFY_API = "http://127.0.0.1:8188"
WORKFLOW_PATH = "/app/workflows/Echoes_of_Peru_v2_api.json"
PROMPTS_PATH = "/app/prompts/prompts.json"

REQUIRED_WEIGHTS = [
    ("/app/ComfyUI/models/unet/flux1-dev-fp8.safetensors", "FLUX_UNET_URL"),
    ("/app/ComfyUI/models/clip/t5xxl_fp8_e4m3fn.safetensors", "FLUX_T5_URL"),
    ("/app/ComfyUI/models/clip/clip_l.safetensors", "FLUX_CLIP_L_URL"),
    ("/app/ComfyUI/models/vae/ae.sft", "FLUX_VAE_URL"),
    ("/app/ComfyUI/models/controlnet/FLUX.1-dev-ControlNet-Union-Pro-2.0-Shakker-Labs.safetensors", "FLUX_CONTROLNET_URL"),
]


def download_if_missing(path: str, env_key: str):
    if os.path.exists(path):
        return
    url = os.environ.get(env_key)
    if not url:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = requests.get(url, stream=True, timeout=600)
    r.raise_for_status()
    with open(path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)


def ensure_weights():
    for path, env_key in REQUIRED_WEIGHTS:
        download_if_missing(path, env_key)
    missing = [p for p, _ in REQUIRED_WEIGHTS if not os.path.exists(p)]
    if missing:
        raise RuntimeError(
            "Missing model weights: " + ", ".join(missing) +
            ". Provide URLs via env vars FLUX_UNET_URL, FLUX_T5_URL, FLUX_CLIP_L_URL, FLUX_VAE_URL, FLUX_CONTROLNET_URL, or bake files into the image."
        )


def start_comfy_server():
    import subprocess
    env = os.environ.copy()
    cmd = ["python3", "main.py", "--listen", "127.0.0.1", "--port", "8188"]
    subprocess.Popen(cmd, cwd=COMFY_DIR, env=env)


def wait_for_comfy(timeout: int = 180):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(f"{COMFY_API}/queue/status", timeout=2)
            if r.status_code == 200:
                return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("ComfyUI API did not start in time")


def read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def override_remove_text_node(workflow: Dict[str, Any], opening: str, closing: str, full_text: str):
    for node_id, node in workflow.items():
        if isinstance(node, dict) and node.get("class_type") in ("Remove Text", "Remove Text Block", "Remove Text Block"):
            if node.get("inputs", {}).get("Opening_tag", "") == opening:
                node["inputs"].update({
                    "Opening_tag": opening,
                    "Closing_tag": closing,
                    "Open_tag_instance": 1,
                    "Close_tag_instance": 1,
                    "Remove_tags": False,
                    "Pass_Through_on_error": True,
                    "Text": full_text,
                })
                return True
    return False


def set_basic_params(workflow: Dict[str, Any], width: Optional[int], height: Optional[int], steps: Optional[int], guidance: Optional[float], seed: Optional[int], use_controlnet: Optional[bool]):
    for node in workflow.values():
        if not isinstance(node, dict):
            continue
        ct = node.get("class_type")
        if ct == "ModelSamplingFlux":
            if width is not None:
                node["inputs"]["width"] = int(width)
            if height is not None:
                node["inputs"]["height"] = int(height)
        elif ct == "BasicScheduler":
            if steps is not None:
                node["inputs"]["steps"] = int(steps)
        elif ct == "FluxGuidance":
            if guidance is not None:
                node["inputs"]["guidance"] = float(guidance)
        elif ct == "RandomNoise":
            if seed is not None:
                node["inputs"]["noise_seed"] = int(seed)
        elif ct == "ControlNetApplySD3":
            if use_controlnet is False:
                node["inputs"]["control_net"] = None
                node["inputs"]["image"] = None


def queue_prompt(prompt_graph: Dict[str, Any]) -> List[str]:
    rq = requests.post(f"{COMFY_API}/prompt", json={"prompt": prompt_graph}, timeout=120)
    rq.raise_for_status()
    prompt_id = rq.json().get("prompt_id")
    if not prompt_id:
        raise RuntimeError("Failed to get prompt_id from ComfyUI")
    images: List[str] = []
    while True:
        time.sleep(0.5)
        h = requests.get(f"{COMFY_API}/history/{prompt_id}", timeout=30)
        if h.status_code != 200:
            continue
        data = h.json()
        if prompt_id not in data:
            continue
        entry = data[prompt_id]
        if "outputs" in entry:
            for node_id, node_out in entry["outputs"].items():
                for k, v in node_out.items():
                    if k == "images":
                        for img in v:
                            images.append(img.get("filename"))
            if images:
                break
        if entry.get("status", {}).get("completed"):
            break
    return images


class PredictInput(BaseModel):
    key: str
    width: Optional[int] = None
    height: Optional[int] = None
    steps: Optional[int] = None
    guidance: Optional[float] = None
    seed: Optional[int] = None
    use_controlnet: Optional[bool] = True
    prompts_text_override: Optional[str] = None


class PredictOutput(BaseModel):
    files: List[str]


app = FastAPI()


@app.on_event("startup")
def _startup():
    ensure_weights()
    t = threading.Thread(target=start_comfy_server, daemon=True)
    t.start()
    wait_for_comfy(timeout=180)


@app.post("/predict", response_model=PredictOutput)
def predict(inp: PredictInput):
    try:
        wf = read_json(WORKFLOW_PATH)
    except Exception as e:
        raise HTTPException(500, f"Failed to read workflow: {e}")

    prompts_text = inp.prompts_text_override or read_text(PROMPTS_PATH)

    override_remove_text_node(wf, "<style>", "</style>", prompts_text)
    open_tag = f"<{inp.key}>"
    close_tag = f"</{inp.key}>"
    override_remove_text_node(wf, open_tag, close_tag, prompts_text)

    set_basic_params(wf, inp.width, inp.height, inp.steps, inp.guidance, inp.seed, inp.use_controlnet)

    files = queue_prompt(wf)
    return PredictOutput(files=[f"/app/ComfyUI/output/{x}" for x in files])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
