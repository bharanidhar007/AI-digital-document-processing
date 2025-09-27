"""AI clients supporting:
- Hugging Face Inference API (if HUGGINGFACE_API_TOKEN set)
- Local transformers/diffusers fallback (if packages installed)
Configuration via environment variables:
- HUGGINGFACE_API_TOKEN: token for HF Inference API
- TEXT_MODEL: optional HF text-generation model to use (e.g. gpt2, EleutherAI/gpt-neo-2.7B)
- IMAGE_MODEL: optional pipeline/model id for diffusers or HF image-api (e.g. runwayml/stable-diffusion-v1-5)

Notes:
- Running diffusers locally requires a capable GPU and appropriate model weights.
- This module provides synchronous functions expected by the task runner.
"""
import os
import time
import base64
import requests

HUGGINGFACE_TOKEN = os.getenv('HUGGINGFACE_API_TOKEN') or os.getenv('OPENAI_API_KEY')
TEXT_MODEL = os.getenv('TEXT_MODEL', 'gpt2')
IMAGE_MODEL = os.getenv('IMAGE_MODEL', 'runwayml/stable-diffusion-v1-5')

def generate_text(prompt: str, max_length: int = 512) -> str:
    """Generate text using HF Inference API if token provided, otherwise use local transformers if available,
    else return a simple placeholder."""
    if HUGGINGFACE_TOKEN:
        url = f"https://api-inference.huggingface.co/models/{TEXT_MODEL}"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_TOKEN}"}
        payload = {"inputs": prompt, "parameters": {"max_new_tokens": 200}}
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        try:
            resp.raise_for_status()
            data = resp.json()
            # HF inference returns a list of candidates or dict with 'generated_text'
            if isinstance(data, list) and 'generated_text' in data[0]:
                return data[0]['generated_text']
            if isinstance(data, dict) and 'generated_text' in data:
                return data['generated_text']
            # for some models HF returns plain text
            if isinstance(data, str):
                return data
            return str(data)
        except Exception as e:
            print('HF text generation failed', e, resp.text if resp is not None else None)

    # Local transformers fallback (best-effort)
    try:
        from transformers import pipeline, set_seed
        gen = pipeline('text-generation', model=TEXT_MODEL, device=-1)
        out = gen(prompt, max_length=max_length, do_sample=True, num_return_sequences=1)
        return out[0].get('generated_text','')
    except Exception as e:
        print('Local transformers fallback failed or not installed:', e)

    # final placeholder
    time.sleep(1)
    return f"(placeholder) Generated text for prompt: {prompt[:200]}"

def generate_image(prompt: str, width: int = 512, height: int = 512) -> bytes:
    """Generate an image. Prefer HF Inference Image API if token present, else use local diffusers if available.
    Returns raw PNG bytes.
    """
    if HUGGINGFACE_TOKEN:
        # Hugging Face image generation via Inference API (text-to-image)
        url = f"https://api-inference.huggingface.co/models/{IMAGE_MODEL}"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_TOKEN}"}
        payload = {"inputs": prompt}
        resp = requests.post(url, headers=headers, json=payload, timeout=120)
        try:
            resp.raise_for_status()
            # For image endpoints HF may return image bytes directly
            content_type = resp.headers.get('content-type','')
            if 'image' in content_type:
                return resp.content
            # or base64 JSON
            data = resp.json()
            if isinstance(data, dict) and data.get('generated_image'):
                return base64.b64decode(data['generated_image'])
            # sometimes returns list of base64 images
            if isinstance(data, list) and isinstance(data[0], dict) and data[0].get('b64_json'):
                return base64.b64decode(data[0]['b64_json'])
        except Exception as e:
            print('HF image generation failed', e, resp.text if resp is not None else None)

    # Local diffusers fallback
    try:
        from diffusers import StableDiffusionPipeline
        import torch
        pipe = StableDiffusionPipeline.from_pretrained(IMAGE_MODEL, torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32)
        if torch.cuda.is_available():
            pipe = pipe.to('cuda')
        image = pipe(prompt, width=width, height=height).images[0]
        from io import BytesIO
        buf = BytesIO()
        image.save(buf, format='PNG')
        return buf.getvalue()
    except Exception as e:
        print('Local diffusers fallback failed or not installed:', e)

    # tiny placeholder 1x1 PNG
    return base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII=")
