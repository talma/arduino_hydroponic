import os
import csv
import json
import logging
import urllib.request
from datetime import datetime, timezone, timedelta
from typing import Any

logger = logging.getLogger(__name__)


def fetch_json(url: str, headers: dict | None = None) -> Any:
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def fetch_github_repo_stats(owner: str, repo: str) -> dict:
    """Fetch public GitHub repo stats (no auth required for public repos)."""
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    headers["User-Agent"] = "claude-scheduled-agent/1.0"

    base = f"https://api.github.com/repos/{owner}/{repo}"
    repo_data = fetch_json(base, headers)
    commits = fetch_json(f"{base}/commits?per_page=10", headers)
    open_issues = fetch_json(f"{base}/issues?state=open&per_page=20", headers)

    return {
        "repo": f"{owner}/{repo}",
        "stars": repo_data.get("stargazers_count", 0),
        "forks": repo_data.get("forks_count", 0),
        "open_issues_count": repo_data.get("open_issues_count", 0),
        "recent_commits": [
            {
                "sha": c["sha"][:7],
                "message": c["commit"]["message"].splitlines()[0],
                "author": c["commit"]["author"]["name"],
                "date": c["commit"]["author"]["date"],
            }
            for c in commits[:5]
        ],
        "open_issues": [
            {"number": i["number"], "title": i["title"], "labels": [l["name"] for l in i["labels"]]}
            for i in open_issues[:10]
        ],
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }


def fetch_hacker_news_top(limit: int = 20) -> dict:
    """Fetch top Hacker News stories."""
    top_ids = fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")[:limit]
    stories = []
    for story_id in top_ids:
        item = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        if item and item.get("type") == "story":
            stories.append(
                {
                    "id": item["id"],
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "score": item.get("score", 0),
                    "comments": item.get("descendants", 0),
                    "author": item.get("by", ""),
                }
            )
    return {"stories": stories, "fetched_at": datetime.now(timezone.utc).isoformat()}


def fetch_csv_from_url(url: str) -> list[dict]:
    """Download and parse a CSV file from a URL."""
    req = urllib.request.Request(url, headers={"User-Agent": "claude-scheduled-agent/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        lines = resp.read().decode("utf-8").splitlines()
    reader = csv.DictReader(lines)
    return list(reader)


def load_json_file(path: str) -> Any:
    with open(path) as f:
        return json.load(f)
