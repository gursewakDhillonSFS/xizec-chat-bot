# Xizec Chat Bot (Render)

FastAPI sidecar using [`agent-chat-widget`](https://github.com/gursewakDhillonSFS/agent-chat-widget).

## Local

```bash
# uses agent-chat-widget venv or: pip install -r requirements.txt
export GROQ_API_KEY=...
python app.py   # http://127.0.0.1:8001
```

## Render

1. Push this folder to GitHub (`xizec-chat-bot`).
2. Create a **Web Service** (Docker) from the repo, or apply `render.yaml`.
3. Set env var `GROQ_API_KEY`.
4. Use plan **Standard (1 GB)** or higher — embeddings + Chroma need the RAM.
5. Point Xizec frontend: `NEXT_PUBLIC_CHAT_API_URL=https://<service>.onrender.com`
