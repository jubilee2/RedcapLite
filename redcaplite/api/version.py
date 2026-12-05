from __future__ import annotations

from .utils import APIRequest, build_payload


def get_version() -> APIRequest:
    return APIRequest(
        payload=build_payload({"content": "version"}),
        response_type="text",
    )
