from pathlib import Path
import requests
from bs4 import BeautifulSoup


def fetch_webpage_text(url: str, max_chars: int = 4000) -> str:
    resp = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    lines = [line.strip() for line in soup.get_text("\n").splitlines() if line.strip()]
    return "\n".join(lines)[:max_chars]


def write_markdown_report(filename: str, content: str) -> str:
    path = Path(filename)
    path.write_text(content, encoding="utf-8")
    return f"Saved report to {path.resolve()}"