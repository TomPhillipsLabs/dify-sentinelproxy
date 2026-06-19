from typing import Any

import requests
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

DEFAULT_BASE_URL = "https://sentinelproxy.tomphillips.uk"


class SentinelproxyProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = credentials.get("api_key")
        if not api_key:
            raise ToolProviderCredentialValidationError("Project API Key is required.")

        base_url = (credentials.get("base_url") or DEFAULT_BASE_URL).rstrip("/")

        # /api/v1/verify is a read-only key check — 200 valid, 401 invalid.
        try:
            resp = requests.get(
                f"{base_url}/api/v1/verify",
                headers={"X-API-Key": api_key},
                timeout=10,
            )
        except Exception as e:
            raise ToolProviderCredentialValidationError(
                f"Could not reach SentinelProxy at {base_url}: {e}"
            )

        if resp.status_code == 200:
            return
        if resp.status_code in (401, 403):
            raise ToolProviderCredentialValidationError(
                "SentinelProxy rejected this API key. Check it in your project's Connect tab."
            )
        raise ToolProviderCredentialValidationError(
            f"Unexpected response from SentinelProxy ({resp.status_code})."
        )
