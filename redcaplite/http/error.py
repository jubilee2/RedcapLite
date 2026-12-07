from __future__ import annotations

from typing import Optional
import requests


class APIException(Exception):
    """Exception raised when the REDCap API returns a non-200 HTTP response."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response: Optional[requests.Response] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response
