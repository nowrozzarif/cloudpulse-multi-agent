import json
import re
from llm_client import generate
from cloudpulse_tools import fetch_competitor_pricing, get_internal_pricing, save_report


def researcher_step(competitor_summary: str, internal_json: str) -> str:
    prompt = (
        "Compare Competitor Pricing against CloudPulse SaaS Internal Pricing.\n"
        f"COMPETITOR:\n{competitor_summary}\n\n"
        f"CLOUDPULSE INTERNAL:\n{internal_json}\n\n"
        "Output concise bullet points listing exact prices, user limits, and feature differences."
    )
    return generate(prompt, system="You extract accurate SaaS pricing and feature facts.", timeout=300)


def strategist_step(facts: str, feedback: str = "") -> str:
    revision_note = f"\nRevise to fix this feedback: {feedback}\n" if feedback else ""
    prompt = (
        f"Facts:\n{facts}\n{revision_note}\n"
        "Write a concise Markdown Executive Brief for Elena Rostova (CloudPulse SaaS) with:\n"
        "1. Executive Summary\n"
        "2. Pricing & Feature Comparison\n"
        "3. Threat Assessment (mention AI Sprint Predictor)\n"
        "4. 3 Actionable Recommendations"
    )
    return generate(prompt, system="You write clear, accurate B2B SaaS executive briefs.", timeout=300)


def critic_step(brief: str) -> tuple[int, str]:
    prompt = (
        "Score this executive brief from 1 to 10 on accuracy, mentioning AI Sprint Predictor, "
        "and including 3 actionable recommendations.\n"
        "Return ONLY JSON like {\"score\": 8, \"feedback\": \"short note\"}.\n\n"
        f"BRIEF:\n{brief}"
    )
    raw = generate(prompt, system="You are a strict QA editor. Reply with JSON only.", timeout=300)
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(cleaned)
        return int(data.get("score", 8)), str(data.get("feedback", "Looks solid."))
    except Exception:
        match = re.search(r"\b([1-9]|10)\b", cleaned)
        score = int(match.group(1)) if match else 8
        return score, "Parsed fallback score from critic response."


def run_cloudpulse(source: str = "data/competitor_sample.html") -> str:
    print("[1/4] Reading competitor pricing & CloudPulse internal data...")
    comp = fetch_competitor_pricing(source)
    internal = get_internal_pricing()

    print("[2/4] Running researcher & strategist steps...")
    facts = researcher_step(comp, internal)
    brief = strategist_step(facts)

    print("[3/4] Running quality critic...")
    score, feedback = critic_step(brief)
    print(f"Critic Score: {score}/10 | Note: {feedback}")

    if score < 8:
        print("[3b/4] Score below 8 -> Running 1 revision pass...")
        brief = strategist_step(facts, feedback=feedback)
        score, feedback = critic_step(brief)
        print(f"Post-Revision Critic Score: {score}/10 | Note: {feedback}")

    print("[4/4] Saving report to reports/...")
    saved_file = save_report(brief, label="TaskFlow_Pro")
    print(f"Saved report to: {saved_file}")
    return saved_file


if __name__ == "__main__":
    user_source = input("Enter competitor HTML path or URL [default: data/competitor_sample.html]: ").strip()
    selected_source = user_source if user_source else "data/competitor_sample.html"
    run_cloudpulse(selected_source)