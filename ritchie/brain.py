"""
brain.py — 0G Compute interface for Ritchie.

Single entry point: ask(messages) -> str
All 0G API calls go through here.
"""

import os
from openai import OpenAI, APIStatusError
from dotenv import load_dotenv

load_dotenv(override=True)

_client = OpenAI(
    base_url=os.environ["OG_CHAT_ENDPOINT"].removesuffix("/chat/completions"),
    api_key=os.environ["OG_CHAT_KEY"],
)

MODEL = os.environ.get("OG_CHAT_MODEL", "zai-org/GLM-5-FP8")


def ask(messages: list[dict], max_tokens: int = 512) -> str:
    """
    Send a list of messages to 0G Compute and return the assistant's reply.

    messages format: [{"role": "system"|"user"|"assistant", "content": "..."}]
    """
    try:
        resp = _client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content.strip()

    except APIStatusError as e:
        code = e.status_code
        body = e.response.text[:300]

        if code == 401:
            raise RuntimeError(
                "0G auth failed — wrong key for this provider/host. "
                "Re-mint your app-sk-... key at pc.0g.ai."
            ) from e
        if code == 400 and "insufficient balance" in body.lower():
            raise RuntimeError(
                "0G provider sub-account has no balance. "
                "Deposit at least 1 0G at pc.0g.ai."
            ) from e
        raise RuntimeError(f"0G Compute error {code}: {body}") from e
