import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()


class APIClientError(Exception):
    """Raised when a request to the FastAPI backend fails."""


class ChatAPIClient:
    def __init__(self, base_url: str | None = None, timeout: int = 60) -> None:
        raw_url = base_url or os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
        self.base_url = raw_url.strip().rstrip("/")
        self.timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        json_payload: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        try:
            response = requests.request(
                method=method,
                url=url,
                json=json_payload,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.exceptions.ConnectionError as exc:
            raise APIClientError(
                f"Cannot connect to backend at {self.base_url}. "
                "Make sure FastAPI is running (uvicorn backend.main:app --reload)."
            ) from exc
        except requests.exceptions.Timeout as exc:
            raise APIClientError("The backend took too long to respond. Please try again.") from exc
        except requests.exceptions.RequestException as exc:
            raise APIClientError(f"Network error: {exc}") from exc

        if not response.ok:
            detail = self._extract_error_detail(response)
            raise APIClientError(detail)

        return response.json()

    @staticmethod
    def _extract_error_detail(response: requests.Response) -> str:
        try:
            data = response.json()
            if isinstance(data, dict) and "detail" in data:
                detail = data["detail"]
                if isinstance(detail, str):
                    return f"Error ({response.status_code}): {detail}"
                return f"Error ({response.status_code}): {detail}"
        except ValueError:
            pass
        return f"Request failed with status {response.status_code}: {response.text[:300]}"

    def create_chat(self) -> dict[str, Any]:
        return self._request("POST", "/chats")

    def list_chats(self) -> list[dict[str, Any]]:
        return self._request("GET", "/chats")

    def get_messages(self, chat_id: str) -> list[dict[str, Any]]:
        return self._request("GET", f"/chats/{chat_id}/messages")

    def send_message(
        self,
        chat_id: str,
        content: str,
        custom_api_key: str | None = None,
    ) -> dict[str, Any]:
        headers: dict[str, str] = {}
        cleaned_key = (custom_api_key or "").strip()
        if cleaned_key:
            headers["X-Gemini-Api-Key"] = cleaned_key
        return self._request(
            "POST",
            f"/chats/{chat_id}/messages",
            json_payload={"content": content},
            headers=headers or None,
        )

    def get_memory(self) -> dict[str, Any]:
        return self._request("GET", "/memory")

    def delete_chat(self, chat_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"/chats/{chat_id}")
