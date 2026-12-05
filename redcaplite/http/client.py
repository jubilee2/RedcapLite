from __future__ import annotations

import logging
import os
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple, Union

import requests

from redcaplite.api.utils import APIRequest, ResponseType, export_response_type
from .handler import check_response, parse_response, write_output_file

logger = logging.getLogger(__name__)

TimeoutType = Optional[Union[float, Tuple[float, float]]]


class Client:
    """Low-level HTTP transport client for the REDCap API."""

    def __init__(
        self,
        url: str,
        token: str,
        *,
        timeout: TimeoutType = 60.0,
        verify: Union[bool, str] = True,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.url = url
        self.token = token
        self.timeout = timeout
        self.verify = verify
        self._owns_session = session is None
        self.session = session if session is not None else requests.Session()

    def close(self) -> None:
        """Close the underlying HTTP session if owned by this client."""
        if self._owns_session:
            self.session.close()

    def __enter__(self) -> Client:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def post(
        self,
        request: Union[APIRequest, Mapping[str, Any]],
        *,
        file_path: Optional[Union[str, os.PathLike[str]]] = None,
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[Union[str, os.PathLike[str]]] = None,
        response_type: Optional[ResponseType] = None,
        empty_columns: Optional[Sequence[str]] = None,
    ) -> Any:
        """Execute a REDCap API POST request, optionally saving raw output, and parse the response."""
        raw_payload: Mapping[str, Any]
        if isinstance(request, APIRequest):
            raw_payload = request.payload
            resolved_type: ResponseType = (
                response_type if response_type is not None else request.response_type
            )
            resolved_empty_cols: Sequence[str] = (
                empty_columns if empty_columns is not None else request.empty_columns
            )
        else:
            raw_payload = request
            resolved_type = (
                response_type
                if response_type is not None
                else export_response_type(str(raw_payload.get("format", "text")))
            )
            resolved_empty_cols = empty_columns if empty_columns is not None else ()

        payload: Dict[str, Any] = dict(raw_payload)
        payload["token"] = self.token
        payload.setdefault("returnFormat", "json")

        response = self._send(payload, file_path=file_path)
        check_response(response)

        if output_file is not None:
            write_output_file(
                response,
                output_file,
                binary=(resolved_type == "bytes"),
            )

        return parse_response(
            response,
            resolved_type,
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            empty_columns=resolved_empty_cols,
        )

    def _send(
        self,
        payload: Mapping[str, Any],
        *,
        file_path: Optional[Union[str, os.PathLike[str]]] = None,
    ) -> requests.Response:
        if file_path is not None:
            with open(file_path, "rb") as file_obj:
                response = self.session.post(
                    self.url,
                    data=payload,
                    files={"file": file_obj},
                    timeout=self.timeout,
                    verify=self.verify,
                )
        else:
            response = self.session.post(
                self.url,
                data=payload,
                timeout=self.timeout,
                verify=self.verify,
            )

        logger.debug("HTTP Status: %s", response.status_code)
        return response
