#!/usr/bin/env python3
"""Minimal Groq API smoke test.

Usage:
  export GROQ_API_KEY="..."
  .venv/bin/python test_groq.py

Optional:
  .venv/bin/python test_groq.py --message "Sadece ok yaz."
"""

from __future__ import annotations

import argparse
import os
import sys

from groq import Groq


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Groq API smoke test")
    parser.add_argument(
        "--model",
        default="openai/gpt-oss-120b",
        help="Groq model name to call",
    )
    parser.add_argument(
        "--message",
        default="Sadece 'ok' yaz.",
        help="User message sent to the model",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("GROQ_API_KEY ortam degiskeni yok. Once key export et.", file=sys.stderr)
        return 1

    client = Groq(api_key=api_key)
    try:
        completion = client.chat.completions.create(
            model=args.model,
            messages=[{"role": "user", "content": args.message}],
            temperature=1,
            max_completion_tokens=128,
            top_p=1,
            reasoning_effort="medium",
            stream=True,
            stop=None,
        )

        for chunk in completion:
            print(chunk.choices[0].delta.content or "", end="")
        print()
        return 0
    except Exception as exc:  # noqa: BLE001 - smoke test script
        print(f"Groq istegi basarisiz: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
