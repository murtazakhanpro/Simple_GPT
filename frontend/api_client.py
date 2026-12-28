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

    def _build_headers(
        self,
        access_token: str | None = None,
        custom_api_key: str | None = None,
    ) -> dict[str, str] | None:
        headers: dict[str, str] = {}
        cleaned_token = (access_token or "").strip()
        if cleaned_token:
            headers["Authorization"] = f"Bearer {cleaned_token}"
        cleaned_key = (custom_api_key or "").strip()
        if cleaned_key:
            headers["X-Gemini-Api-Key"] = cleaned_key
        return headers or None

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
                return f"Error ({response.status_code}): {data['detail']}"
        except ValueError:
            pass
        return f"Request failed with status {response.status_code}: {response.text[:300]}"

    # --- Auth ---
    def signup(self, username: str, email: str, password: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/auth/signup",
            json_payload={"username": username, "email": email, "password": password},
        )

    def verify(self, email: str, verification_code: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/auth/verify",
            json_payload={"email": email, "verification_code": verification_code},
        )

    def login(self, email: str, password: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/auth/login",
            json_payload={"email": email, "password": password},
        )

    # --- Stateless Guest Mode ---
    def guest_chat(
        self,
        messages: list[dict[str, str]],
        custom_api_key: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/guest/chat",
            json_payload={"messages": messages},
            headers=self._build_headers(custom_api_key=custom_api_key),
        )

    # --- Protected Account Endpoints ---
    def create_chat(self, access_token: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/chats",
            headers=self._build_headers(access_token=access_token),
        )

    def list_chats(self, access_token: str) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            "/chats",
            headers=self._build_headers(access_token=access_token),
        )

    def get_messages(self, chat_id: str, access_token: str) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/chats/{chat_id}/messages",
            headers=self._build_headers(access_token=access_token),
        )

    def send_message(
        self,
        chat_id: str,
        content: str,
        access_token: str,
        custom_api_key: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/chats/{chat_id}/messages",
            json_payload={"content": content},
            headers=self._build_headers(
                access_token=access_token,
                custom_api_key=custom_api_key,
            ),
        )

    def get_memory(self, access_token: str) -> dict[str, Any]:
        return self._request(
            "GET",
            "/memory",
            headers=self._build_headers(access_token=access_token),
        )

    def delete_chat(self, chat_id: str, access_token: str) -> dict[str, Any]:
        return self._request(
            "DELETE",
            f"/chats/{chat_id}",
            headers=self._build_headers(access_token=access_token),
        )
