import os
import json
import logging
from datetime import datetime, timezone
from anthropic import Anthropic

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class BaseAgent:
    """Base class for all scheduled Claude agents."""

    def __init__(self, agent_name: str, model: str = "claude-opus-4-8"):
        self.agent_name = agent_name
        self.model = model
        self.client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    def think(self, system_prompt: str, user_message: str, max_tokens: int = 4096) -> str:
        logger.info(f"[{self.agent_name}] Calling Claude ({self.model})")
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def save_result(self, result: dict, output_dir: str = "outputs") -> str:
        os.makedirs(output_dir, exist_ok=True)
        filename = f"{output_dir}/{self.agent_name}_{self.run_id}.json"
        with open(filename, "w") as f:
            json.dump({"agent": self.agent_name, "run_id": self.run_id, **result}, f, indent=2)
        logger.info(f"[{self.agent_name}] Result saved to {filename}")
        return filename

    def run(self):
        raise NotImplementedError("Subclasses must implement run()")
