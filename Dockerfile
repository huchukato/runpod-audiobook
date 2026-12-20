FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg git espeak-ng sox libsox-fmt-all \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# torch cu128: sm_80 through sm_120 (Blackwell) — the whole Runpod fleet works
RUN pip install --no-cache-dir torch==2.9.1 torchaudio==2.9.1 \
    --index-url https://download.pytorch.org/whl/cu128

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Prebuilt flash-attn wheel (no CUDA toolkit in the slim image to compile one);
# if it ever goes missing the worker still runs — qwen_tts falls back to manual attention.
RUN pip install --no-cache-dir "https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3+cu12torch2.9cxx11abiTRUE-cp312-cp312-linux_x86_64.whl" \
    || echo "flash-attn wheel unavailable — continuing without it"

COPY . .

# Bake model weights into the image (download only — no load at build time)
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-Base'); snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign'); snapshot_download('hexgrad/Kokoro-82M')" \
    && python -m spacy download en_core_web_sm

CMD ["python", "-u", "handler.py"]
