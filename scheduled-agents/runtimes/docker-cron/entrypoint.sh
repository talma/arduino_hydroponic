#!/bin/bash
set -e

# Write ANTHROPIC_API_KEY into cron environment
printenv | grep -E '^(ANTHROPIC_API_KEY|GITHUB_TOKEN)=' >> /etc/environment

echo "Starting cron daemon..."
cron -f
