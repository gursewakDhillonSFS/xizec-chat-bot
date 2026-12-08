"""Xizec chat-bot API powered by agent-chat-widget (local + Render)."""

from __future__ import annotations

import os
import threading
from pathlib import Path

from agent_chat_widget import AgentChatBot, BotConfig, ThemeConfig

ROOT = Path(__file__).resolve().parent
DOCS_DIR = ROOT / "docs"

# Ephemeral disk on Render free/starter; optional persistent mount at /data
PERSIST_DIR = Path(os.environ.get("CHROMA_PERSIST_DIR", str(ROOT / ".chroma_db")))

PUBLIC_PAGES = [
    "https://xizec-webapp.vercel.app/",
    "https://xizec-webapp.vercel.app/about",
    "https://xizec-webapp.vercel.app/why-xizec",
    "https://xizec-webapp.vercel.app/our-focus",
    "https://xizec-webapp.vercel.app/clients",
    "https://xizec-webapp.vercel.app/contact",
]

bot = AgentChatBot(
    config=BotConfig(
        title="Xizec Support",
        subtitle="Ask about services, company, and contact",
        welcome_message=(
            "Hi! I can help with XIZEC services, why choose us, and how to get in touch."
        ),
        icon="💬",
        position="bottom-right",
        theme=ThemeConfig(
            primary_color="#FFC300",
            primary_text_color="#111111",
            background_color="#ffffff",
            surface_color="#F4F2EA",
            text_color="#3D3D3D",
        ),
        enable_mcp_billing=False,
        enable_web_search=False,
        cors_origins=[
            o.strip()
            for o in os.environ.get("CORS_ORIGINS", "*").split(",")
            if o.strip()
        ],
        persist_directory=str(PERSIST_DIR),
    ),
    dotenv_path=ROOT / ".env",
)

# ASGI app for uvicorn / Render
app = bot.app

_ingest_lock = threading.Lock()
_ingest_done = False


def ingest_knowledge() -> None:
    """Load FAQ markdown + public pages into Chroma (safe to call once)."""
    global _ingest_done
    with _ingest_lock:
        if _ingest_done:
            return
        for md_file in sorted(DOCS_DIR.glob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            chunks = bot.ingest_text(text, source=md_file.name)
            print(f"Ingested {md_file.name}: {chunks} chunks", flush=True)
        try:
            url_chunks = bot.ingest_urls(PUBLIC_PAGES)
            print(f"Ingested {len(PUBLIC_PAGES)} public pages: {url_chunks} chunks", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"Warning: public page ingest partially failed: {exc}", flush=True)
        _ingest_done = True
        print("Knowledge ingest complete.", flush=True)


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8001"))
    # Ingest in background so Render can bind PORT / pass health checks quickly.
    threading.Thread(target=ingest_knowledge, name="kb-ingest", daemon=True).start()
    print(f"Xizec chat API → http://{host}:{port}", flush=True)
    bot.serve(host=host, port=port)
