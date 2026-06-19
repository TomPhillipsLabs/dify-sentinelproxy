from collections.abc import Generator
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

DEFAULT_BASE_URL = "https://sentinelproxy.tomphillips.uk"


class SentinelproxyTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        credentials = self.runtime.credentials
        api_key = credentials.get("api_key")
        base_url = (credentials.get("base_url") or DEFAULT_BASE_URL).rstrip("/")

        latency = tool_parameters.get("latency_ms") or 0
        try:
            latency = int(latency)
        except (TypeError, ValueError):
            latency = 0

        payload = {
            "system_prompt": tool_parameters.get("system_prompt") or "",
            "user_input": tool_parameters.get("user_input") or "",
            "llm_response": tool_parameters.get("llm_response"),
            "latency_ms": latency,
        }

        resp = requests.post(
            f"{base_url}/api/v1/ingest",
            headers={"X-API-Key": api_key, "Content-Type": "application/json"},
            json=payload,
            timeout=10,
        )

        try:
            body = resp.json()
        except ValueError:
            body = {"raw": resp.text[:500]}

        yield self.create_json_message({"status_code": resp.status_code, "response": body})

        if resp.status_code == 200:
            yield self.create_text_message("Logged to SentinelProxy for evaluation.")
        else:
            yield self.create_text_message(
                f"SentinelProxy returned HTTP {resp.status_code}."
            )
