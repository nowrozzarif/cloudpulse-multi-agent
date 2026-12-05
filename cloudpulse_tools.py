import json
from datetime import datetime
from pathlib import Path
import requests
from bs4 import BeautifulSoup


def fetch_competitor_pricing(source: str = "data/competitor_sample.html") -> str:
    if source.startswith("http://") or source.startswith("https://"):
        resp = requests.get(source, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        html = resp.text
    else:
        path = Path(source)
        if not path.exists():
            return f"Error: File not found at {source}"
        html = path.read_text(encoding="utf-8")

    soup = BeautifulSoup(html, "html.parser")
    comp_name = soup.find("h1", id="competitor-name")
    banner = soup.find("p", class_="update-banner")
    cards = soup.find_all("div", class_="plan-card")

    lines = [
        f"Competitor: {comp_name.get_text(strip=True) if comp_name else 'Unknown'}",
        f"Latest Update: {banner.get_text(strip=True) if banner else 'None'}",
        "Pricing Plans:",
    ]
    for card in cards:
        title = card.find("h2", class_="plan-title")
        price = card.find("span", class_="plan-price")
        features = card.find("p", class_="plan-features")
        lines.append(
            f"- {title.get_text(strip=True) if title else 'Plan'}: "
            f"{price.get_text(strip=True) if price else 'N/A'} | "
            f"Features: {features.get_text(strip=True) if features else 'N/A'}"
        )
    return "\n".join(lines)


def get_internal_pricing(json_path: str = "data/cloudpulse_internal.json") -> str:
    path = Path(json_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    return json.dumps(data, indent=2)


def save_report(markdown_text: str, label: str = "TaskFlow_Pro") -> str:
    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_label = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in label)
    out_path = reports_dir / f"brief_{safe_label}_{stamp}.md"
    out_path.write_text(markdown_text, encoding="utf-8")
    return str(out_path.resolve())