import httpx
from app.constants import LLM_API_BASE_URL, LLM_QUERY_ENDPOINT, LLM_REQUEST_TIMEOUT_SECONDS
from app.exceptions import LLMServiceError

_RESPONSE_KEYS = ("response", "text", "message", "content", "answer", "output")


def _extract_text(data: dict) -> str:
    for key in _RESPONSE_KEYS:
        if key in data and isinstance(data[key], str):
            return data[key]
    return str(data)


class LLMService:
    def __init__(self, api_token: str):
        self._api_token = api_token
        self._url = f"{LLM_API_BASE_URL}{LLM_QUERY_ENDPOINT}"

    def _headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._api_token}",
        }

    def _post(self, payload: dict) -> str:
        try:
            with httpx.Client(timeout=LLM_REQUEST_TIMEOUT_SECONDS) as client:
                response = client.post(self._url, headers=self._headers(), json=payload)
                response.raise_for_status()
                data = response.json()
                return _extract_text(data) if isinstance(data, dict) else str(data)
        except httpx.HTTPStatusError as exc:
            raise LLMServiceError(
                f"LLM API returned HTTP {exc.response.status_code}: {exc.response.text}"
            )
        except httpx.RequestError as exc:
            raise LLMServiceError(f"LLM API request failed: {exc}")

    def query(self, prompt: str) -> str:
        return self._post({"prompt": prompt})

    def query_with_pdf(self, prompt: str, pdf_base64: str) -> str:
        return self._post({"prompt": prompt, "pdfBase64": pdf_base64})

    def query_with_image(self, prompt: str, image_base64: str, image_media_type: str) -> str:
        return self._post({
            "prompt": prompt,
            "imageBase64": image_base64,
            "imageMediaType": image_media_type,
        })
