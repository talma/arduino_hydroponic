# Claude Scheduled Agents

Scheduled data-processing agents powered by the Claude API. Each agent fetches
data, sends it to Claude for analysis, and writes a structured JSON report.

Three deployment runtimes are provided — pick the one that fits your
infrastructure.

---

## Project layout

```
scheduled-agents/
├── agents/
│   ├── base_agent.py        # Claude API wrapper + result persistence
│   ├── data_fetcher.py      # Data-source helpers (HN, GitHub, CSV)
│   └── data_processor.py   # Concrete agents + CLI entry-point
├── runtimes/
│   ├── github-actions/      # Cron workflows (.github/workflows/)
│   ├── docker-cron/         # Dockerfile + docker-compose + system crontab
│   └── aws-lambda/          # Lambda handler + SAM template
├── .env.example
└── requirements.txt
```

---

## Agents

| Agent | What it does | Schedule |
|---|---|---|
| `HackerNewsDigestAgent` | Fetches HN top 20 stories, asks Claude to identify trends | Daily 08:00 UTC |
| `GitHubRepoHealthAgent` | Fetches repo stats + open issues, asks Claude for a health report | Weekly Monday 09:00 UTC |

Output is a JSON file saved to `agents/outputs/` (or `/tmp/` on Lambda).

---

## Quick start (local)

```bash
cd scheduled-agents
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...

# Run HN digest now
python agents/data_processor.py hn

# Run GitHub health check
python agents/data_processor.py gh anthropics anthropic-sdk-python
```

---

## Runtime 1: GitHub Actions

Workflows live in `.github/workflows/` and are triggered by cron schedules.

**Setup:**

1. Add `ANTHROPIC_API_KEY` as a GitHub Actions secret in your repo settings.
2. Push this directory — both workflows activate automatically.

| Workflow | Cron | Manual trigger |
|---|---|---|
| `daily-digest.yml` | `0 8 * * *` | Yes |
| `repo-health.yml` | `0 9 * * 1` | Yes (with `owner`/`repo` inputs) |

Reports are uploaded as workflow artifacts (retained 30 days).

---

## Runtime 2: Docker + cron

Runs the agents inside a container using the system cron daemon.

```bash
cd scheduled-agents

# Copy and fill in your API key
cp .env.example .env
# edit .env

docker compose -f runtimes/docker-cron/docker-compose.yml up -d
```

Outputs are persisted to a named Docker volume (`agent-outputs`).
Logs stream to `/var/log/agent.log` inside the container.

---

## Runtime 3: AWS Lambda + EventBridge

Uses AWS SAM. Each agent is a separate Lambda triggered by an EventBridge cron rule.

**Prerequisites:** AWS CLI + SAM CLI installed and configured.

```bash
# Store your API key in SSM Parameter Store
aws ssm put-parameter \
  --name /claude-agents/anthropic-api-key \
  --value "sk-ant-..." \
  --type SecureString

# Build and deploy
cd runtimes/aws-lambda
sam build
sam deploy --guided
```

---

## Adding a new agent

1. Create a subclass of `BaseAgent` in `agents/data_processor.py`.
2. Implement `run()` — fetch data, call `self.think()`, call `self.save_result()`.
3. Add a cron trigger in whichever runtime(s) you use.

---

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Your Anthropic API key |
| `GITHUB_TOKEN` | No | Increases GitHub API rate limit from 60 to 5000 req/hr |
