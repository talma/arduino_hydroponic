"""
Data processing agent — fetches data, sends it to Claude for analysis,
and writes a structured report. Designed to run unattended on a schedule.
"""

import json
import logging
import sys

from base_agent import BaseAgent
from data_fetcher import fetch_hacker_news_top, fetch_github_repo_stats

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a data analyst agent. You receive raw data and produce a concise,
structured JSON report. Always reply with valid JSON only — no markdown, no
extra text. The JSON must include the following top-level keys:
- "summary": one-paragraph plain-text summary
- "key_findings": list of 3-5 bullet strings
- "anomalies": list of anything unusual (empty list if none)
- "recommended_actions": list of actionable next steps
- "sentiment": one of "positive" | "neutral" | "negative"
"""


class HackerNewsDigestAgent(BaseAgent):
    """Fetches HN top stories and produces a tech-trend digest."""

    def __init__(self):
        super().__init__(agent_name="hn_digest")

    def run(self) -> dict:
        logger.info("[hn_digest] Fetching Hacker News top stories")
        raw = fetch_hacker_news_top(limit=20)

        prompt = (
            "Analyze these Hacker News top stories and identify tech trends, "
            "dominant topics, and anything noteworthy:\n\n"
            + json.dumps(raw["stories"], indent=2)
        )

        analysis_text = self.think(SYSTEM_PROMPT, prompt)
        try:
            analysis = json.loads(analysis_text)
        except json.JSONDecodeError:
            analysis = {"raw_response": analysis_text}

        result = {"input_stories": len(raw["stories"]), "fetched_at": raw["fetched_at"], **analysis}
        self.save_result(result)
        return result


class GitHubRepoHealthAgent(BaseAgent):
    """Checks a GitHub repo's health and summarises open issues / recent activity."""

    def __init__(self, owner: str, repo: str):
        super().__init__(agent_name=f"gh_health_{owner}_{repo}")
        self.owner = owner
        self.repo = repo

    def run(self) -> dict:
        logger.info(f"[{self.agent_name}] Fetching stats for {self.owner}/{self.repo}")
        raw = fetch_github_repo_stats(self.owner, self.repo)

        prompt = (
            f"Analyze the health of the GitHub repository '{self.owner}/{self.repo}'. "
            "Here is its current data:\n\n" + json.dumps(raw, indent=2)
        )

        analysis_text = self.think(SYSTEM_PROMPT, prompt)
        try:
            analysis = json.loads(analysis_text)
        except json.JSONDecodeError:
            analysis = {"raw_response": analysis_text}

        result = {"repo": f"{self.owner}/{self.repo}", "stats": raw, **analysis}
        self.save_result(result)
        return result


def main():
    agent_type = sys.argv[1] if len(sys.argv) > 1 else "hn"

    if agent_type == "hn":
        agent = HackerNewsDigestAgent()
    elif agent_type == "gh" and len(sys.argv) == 4:
        agent = GitHubRepoHealthAgent(owner=sys.argv[2], repo=sys.argv[3])
    else:
        print("Usage: python data_processor.py hn")
        print("       python data_processor.py gh <owner> <repo>")
        sys.exit(1)

    result = agent.run()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
