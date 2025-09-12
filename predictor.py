import os
import json
import re
import time
import threading
from typing import Dict, Any, List, Optional

import requests
from fastapi import FastAPI
from pydantic import BaseModel

COMFY_DIR = "/app/ComfyUI"
COMFY_API = "http://127.0.0.1:8188"
WORKFLOW_PATH = "/app/workflows/Echoes_of_Peru_v2_api.json"
PROMPTS_PATH = "/app/prompts/prompts.json"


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


def extract_tag_block(doc: str, tag: str) -> str:
    open_tag = f"<{tag}>"
    close_tag = f"</{tag}>"
    m = re.search(re.escape(open_tag) + r"(.*?)" + re.escape(close_tag), doc, flags=re.DOTALL | re.IGNORECASE)
    if not m:
        raise ValueError(f"Tag block not found: {open_tag} ... {close_tag}")
    return m.group(1).strip()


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
    t = threading.Thread(target=start_comfy_server, daemon=True)
    t.start()
    wait_for_comfy(timeout=180)


@app.post("/predict", response_model=PredictOutput)
def predict(inp: PredictInput):
    wf = read_json(WORKFLOW_PATH)
    if inp.prompts_text_override:
        prompts_text = inp.prompts_text_override
    else:
        with open(PROMPTS_PATH, "r", encoding="utf-8") as f:
            prompts_text = f.read()

    # We rely on your existing Remove Text nodes to pick up <style> and the selected key

    files = queue_prompt(wf)
    return PredictOutput(files=[f"/app/ComfyUI/output/{x}" for x in files])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
