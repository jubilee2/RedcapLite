# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog, with entries listed in reverse chronological order.

## [Unreleased]

- No changes yet.

## [3.0.0]

### Added
- Introduced declarative `APIRequest(payload, response_type, empty_columns)` specifications in `redcaplite.api` to decouple REDCap request `format` parameters from HTTP response parsing.
- Upgraded `@field_to_index`, `@optional_field`, `@require_field`, and `@json_data_formatter` (`@data_formatter`) decorators in `redcaplite.api` to preserve exact function signatures and static types (`ParamSpec`) while supporting both `APIRequest` and `dict` payloads.
- Added `requests.Session` connection pooling, context manager support (`with RedcapClient(...) as client:`), configurable `timeout` (default `60.0s`), and `verify` options on `Client` and `RedcapClient`.
- Added optional `output_file` raw persistence across all text, JSON, CSV, XML, and binary download endpoints (`get_file`, `export_pdf`, `export_file_repository`).
- Added centralized `CSV_EMPTY_SCHEMAS` so empty CSV responses on fixed-schema endpoints (`get_arms`, `get_dags`, `get_events`, `get_field_names`, `get_instruments`, `get_form_event_mappings`, `get_logs`, `get_metadata`, `get_repeating_forms_events`, `get_participant_list`, `get_users`, `get_user_roles`, `get_user_role_mappings`, `list_file_repository`) return zero-row `DataFrame`s with expected columns.
- Added unified `DataFrame`, `list[dict]`, `dict`, and `str` payload serialization across all `import_*` methods.
- Added `status_code` and `response` attributes on `APIException` (exported directly from `redcaplite`) and PEP 561 `py.typed` marker.

### Changed
- Refocused package on the lightweight Python SDK (`pandas>=2.0`, `requests>=2.28`, `requires-python >= 3.10`), deferring CLI re-integration to 4.0.
- Binary download methods (`get_file`, `export_pdf`, `export_file_repository`) now return raw `bytes` in memory without writing to disk unless `output_file` is provided.
- Standardized count-returning `import_*` and `delete_*` methods to consistently return `int` regardless of whether input data is a `DataFrame` or JSON structure.
- Replaced unconditional `print('HTTP Status: ...')` stdout output with `logging.getLogger(__name__).debug(...)`.
- Prevented in-place mutation of caller payload dictionaries when attaching `token` and `returnFormat`.
- Excluded `tests/integration` (live REDCap server tests) from the default `pytest` run via `norecursedirs`; run them explicitly with `REDCAP_API_URL=... REDCAP_API_TOKEN=... pytest tests/integration`.

### Removed
- Removed the unused legacy HTTP handler decorators from `redcaplite.http` (`response_error_handler`, `csv_handler`, `json_handler`, `text_handler`, `file_download_handler`, `file_upload_handler`); `Client` now uses `check_response`, `parse_response`, and `write_output_file`.

### Fixed
- Fixed `import_records` with `returnContent="auto_ids"`, `"ids"`, `"count"`, and `"nothing"` when importing `DataFrame` / CSV payloads.
- Fixed single-column, zero-row CSV exports (e.g., `"record_id\n"`) returning a raw string instead of an empty `DataFrame`.
- Fixed `export_records` and `get_report` not forwarding `csvDelimiter` and `decimalCharacter` to `pandas.read_csv`.
- Fixed `create_project` and `generate_next_record_name` attempting `response.json()` on unquoted hex tokens or string record IDs, and fixed `delete_file` / `delete_file_repository` / `rename_record` failing on empty 200 OK bodies.
- Fixed non-JSON (XML, plain-text, and HTML) error handling in `check_response`, and fixed filename `=` parsing, RFC 2231 (`filename*=UTF-8''...`) decoding, and path traversal sanitization in header filename extraction.
- Replaced all mutable default arguments (`[]`, `{}`) across `RedcapClient` with `None`.
