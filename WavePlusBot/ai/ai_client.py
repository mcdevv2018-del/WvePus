import asyncio
import base64
import json
import logging
from io import BytesIO

import aiohttp
from google import genai
from google.genai import types

from config import GEMINI_API_KEY, SUBJECT_PROMPTS

logger = logging.getLogger(__name__)

_client = None

def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client

MODELS = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
]

async def ask_ai(
    subject: str,
    question: str,
    history: list[dict],
    image_bytes: bytes | None = None,
    detail: str = "Normal",
    level: str = "GCSE",
) -> str:
    system = SUBJECT_PROMPTS.get(subject, SUBJECT_PROMPTS["maths"])
    system += f"\nResponse detail: {detail}. Explanation level: {level}."

    contents = []
    for msg in history[-6:]:  # keep last 6 turns for context
        contents.append(
            types.Content(
                role=msg["role"],
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )

    user_parts = []
    if image_bytes:
        user_parts.append(
            types.Part.from_bytes(data=image_bytes, mime_type="image/png")
        )
    user_parts.append(types.Part.from_text(text=question))
    contents.append(types.Content(role="user", parts=user_parts))

    client = _get_client()
    loop   = asyncio.get_running_loop()
    last_error = None

    for model in MODELS:
        try:
            resp = await loop.run_in_executor(
                None,
                lambda m=model: client.models.generate_content(
                    model=m,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system,
                        max_output_tokens=2048,
                        temperature=0.3,
                    ),
                ),
            )
            return resp.text.strip()
        except Exception as e:
            last_error = e
            logger.warning("Model %s failed: %s", model, e)
            continue

    raise RuntimeError(f"All AI models failed. Last error: {last_error}")

async def download_image(url: str) -> bytes:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                raise ValueError(f"Failed to download image: HTTP {resp.status}")
            return await resp.read()
