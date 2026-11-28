import os
import subprocess
import sys
from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_staged_diff() -> str:
    """Capture staged changes from git."""
    result = subprocess.run(
        ["git", "diff", "--cached"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def review_diff(diff_text: str) -> str:
    """Send staged git diff to Gemini 2.5 Flash for code review and commit message."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY missing in .env file.")

    client = genai.Client(api_key=api_key)
    prompt = (
        "You are a senior software engineer reviewing staged Git changes.\n"
        "1. Point out any bugs, security risks, or edge cases concisely.\n"
        "2. Suggest one Conventional Commit message (e.g., feat:, fix:, chore:).\n\n"
        f"Git Diff:\n```diff\n{diff_text}\n```"
    )
    response = client.models.generate_content(
        MODEL_NAME = "gemini-3.8-flash",
        contents=prompt,
    )
    return response.text


if __name__ == "__main__":
    diff = get_staged_diff()
    if not diff:
        print("No staged changes found. Run 'git add <file>' first.")
        sys.exit(0)

    print("Analyzing staged changes with Gemini...\n")
    print(review_diff(diff))
