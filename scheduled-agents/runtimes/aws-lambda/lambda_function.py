"""
AWS Lambda handler for scheduled Claude agent runs.
Triggered by EventBridge Scheduler (cron expression).
ANTHROPIC_API_KEY must be set as a Lambda environment variable or fetched from SSM/Secrets Manager.
"""

import json
import logging
import os
import sys

# When deployed, Lambda includes /var/task on sys.path.
# Agents are packaged alongside this file.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "agents"))

from data_processor import HackerNewsDigestAgent, GitHubRepoHealthAgent  # noqa: E402

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event: dict, context) -> dict:
    """
    Event payload examples
    ----------------------
    HN digest:
        {"agent": "hn_digest"}

    Repo health:
        {"agent": "gh_health", "owner": "anthropics", "repo": "anthropic-sdk-python"}
    """
    agent_type = event.get("agent", "hn_digest")
    logger.info(f"Received event: {json.dumps(event)} | agent={agent_type}")

    if agent_type == "hn_digest":
        agent = HackerNewsDigestAgent()
    elif agent_type == "gh_health":
        owner = event.get("owner", "anthropics")
        repo = event.get("repo", "anthropic-sdk-python")
        agent = GitHubRepoHealthAgent(owner=owner, repo=repo)
    else:
        return {"statusCode": 400, "body": f"Unknown agent type: {agent_type}"}

    result = agent.run()

    return {
        "statusCode": 200,
        "body": json.dumps(
            {"agent": agent_type, "run_id": agent.run_id, "summary": result.get("summary", "")},
            indent=2,
        ),
    }
