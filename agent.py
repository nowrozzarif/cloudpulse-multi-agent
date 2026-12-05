from llm_client import generate
from tools import fetch_webpage_text, write_markdown_report


def researcher_agent(topic: str, url: str) -> str:
    raw_text = fetch_webpage_text(url, max_chars=1200)
    prompt = (
        f"Topic: {topic}\n\n"
        f"Extract concise key facts, numbers, and takeaways from this page text:\n{raw_text}"
    )
    return generate(prompt, system="You are a concise technical research agent.", timeout=300)


def writer_agent(topic: str, notes: str) -> str:
    prompt = (
        f"Topic: {topic}\n\n"
        f"Research Notes:\n{notes}\n\n"
        "Write a clear, well-structured Markdown briefing with headings and bullet points."
    )
    return generate(prompt, system="You are a technical editor writing clean Markdown reports.", timeout=300)


def run_workflow(topic: str, url: str, output_file: str = "cloudpulse_brief.md") -> str:
    notes = researcher_agent(topic, url)
    report = writer_agent(topic, notes)
    return write_markdown_report(output_file, report)


if __name__ == "__main__":
    result = run_workflow(
        topic="Python requests documentation overview",
        url="https://docs.python-requests.org/en/latest/",
        output_file="cloudpulse_brief.md",
    )
    print(result)