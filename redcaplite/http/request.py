from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Dict, Literal, Tuple

ResponseType = Literal['json', 'csv', 'text', 'count', 'ids', 'empty', 'bytes', 'background']


@dataclass
class APIRequest:
    payload: Dict[str, Any]
    response_type: ResponseType
    empty_columns: Tuple[str, ...] = ()

    def merge_payload(self, extra: Mapping[str, Any]) -> APIRequest:
        self.payload.update(extra)
        return self
