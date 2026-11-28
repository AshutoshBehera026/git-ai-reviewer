import os
import subprocess
import sys

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()

MODEL_NAME = "gemini-3.8-flash"


class ReviewOutput(BaseModel):
    summary: str
    risks: list[str]
    commit_message: str


def get_staged_diff() -> str:
    """Capture staged changes from git."""
    result = subprocess.run(
        ["git", "diff", "--cached"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return result.stdout.strip()


def review_diff(diff_text: str) -> str:
    """Send staged git diff to Gemini for structured JSON review."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing in .env file.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=f"Review this git diff:\n{diff_text}",
        config={
            "response_mime_type": "application/json",
            "response_schema": ReviewOutput,
        },
    )
    return response.text


if __name__ == "__main__":
    diff = get_staged_diff()
    if not diff:
        print("No staged changes found. Run 'git add <file>' first.")
        sys.exit(0)

    print(review_diff(diff))