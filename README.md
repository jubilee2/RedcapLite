# `redcaplite`

![pytest](https://github.com/jubilee2/RedcapLite/actions/workflows/python-app.yml/badge.svg?branch=main)
![PyPI - Version](https://img.shields.io/pypi/v/redcaplite)
![PyPI - Downloads](https://img.shields.io/pypi/dm/redcaplite)
[![PyPI Downloads](https://static.pepy.tech/badge/redcaplite/month)](https://pepy.tech/projects/redcaplite)
[![PyPI Downloads](https://static.pepy.tech/badge/redcaplite)](https://pepy.tech/projects/redcaplite)

**Lightweight, user-friendly Python client for the REDCap API.**

`redcaplite` makes it easy to connect to your REDCap project and perform common operations with minimal code. Whether you're a researcher automating data pulls or a developer building integrations, `redcaplite` keeps things simple, predictable, and efficient.

## Key Features

-   **REDCap-native parameter names:** Zero translation overhead from official REDCap API documentation.
-   **Lean dependencies:** Requires only `requests` and `pandas>=2.0` on Python 3.10+.
-   **Fully typed (`py.typed`):** Complete type hints across `RedcapClient`, API request builders, and HTTP transport.
-   **Seamless DataFrame & JSON workflows:** Export as JSON or `pandas.DataFrame` (including schema-aware empty CSV DataFrames), and pass `DataFrame`, `list[dict]`, `dict`, or `str` directly into `import_*` methods.
-   **Optional raw response persistence (`output_file`):** Keep parsed objects in memory while optionally saving raw responses or downloaded files to disk.

## Prerequisites
Before using `redcaplite`, you need to obtain two key pieces of information from your REDCap project's API page:
-   **API URL:** The web address (URL) for your REDCap API (e.g., `https://redcap.yourinstitution.org/api/`).
-   **API Token:** Your unique access token for authenticating API requests to your REDCap project.

## Installation

### From PyPI (Recommended)
```sh
pip install redcaplite
```

### From Source (for Development)
```sh
git clone https://github.com/jubilee2/RedcapLite.git
cd RedcapLite
pip install -e ".[dev]"
```

## Quick Start

```python
from redcaplite import APIException, RedcapClient

API_URL = "YOUR_REDCAP_API_URL"
API_TOKEN = "YOUR_REDCAP_API_TOKEN"

try:
    with RedcapClient(API_URL, API_TOKEN, timeout=60.0) as client:
        project_info = client.get_project()
        print(f"Project ID: {project_info.get('project_id')}")
        print(f"Project Title: {project_info.get('project_title')}")
except APIException as exc:
    print(f"REDCap API error (HTTP {exc.status_code}): {exc}")
```

## Detailed Usage

### Creating an Instance

`RedcapClient` reuses a `requests.Session` for connection pooling and supports context manager usage (`with RedcapClient(...) as client:`), configurable `timeout`, and SSL `verify`:

```python
from redcaplite import RedcapClient

client = RedcapClient(
    "https://redcap.yourinstitution.org/api/",
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    timeout=60.0,
    verify=True,
)
```

### Methods

<details>
<summary>Click to expand/collapse the full list of API methods</summary>

| API Name | Export | Import / Action | Delete |
|---|---|---|---|
| Arms | `get_arms()` | `import_arms()` | `delete_arms()` |
| DAGs | `get_dags()` | `import_dags()`<br>`switch_dag()` | `delete_dags()` |
| User DAG Mapping | `get_user_dag_mappings()` | `import_user_dag_mappings()` |  |
| Events | `get_events()` | `import_events()` | `delete_events()` |
| Field Names | `get_field_names()` |  |  |
| File | `get_file()` | `import_file()` | `delete_file()` |
| File Repository (File) | `export_file_repository()` | `import_file_repository()` | `delete_file_repository()` |
| File Repository (Folder)| `list_file_repository()` | `create_folder_file_repository()` |  |
| Instrument | `get_instruments()` |  |  |
| Instrument (PDF)| `export_pdf()` |  |  |
| Form Event Mapping | `get_form_event_mappings()` | `import_form_event_mappings()` |  |
| Log | `get_logs()` |  |  |
| Metadata | `get_metadata()` | `import_metadata()` |  |
| Project | `get_project()`<br>`get_project_xml()` | `import_project_settings()` |  |
| Project (super user) |  | `create_project()` |  |
| Record | `export_records()`<br>`generate_next_record_name()` | `import_records()`<br>`rename_record()` | `delete_records()` |
| Repeating Forms Events | `get_repeating_forms_events()` | `import_repeating_forms_events()` |  |
| Report | `get_report()` |  |  |
| Version | `get_version()` |  |  |
| Survey | `get_survey_link()`<br>`get_survey_queue_link()`<br>`get_survey_return_code()`<br>`get_participant_list()` |  |  |
| Users | `get_users()` | `import_users()` | `delete_users()` |
| User Role | `get_user_roles()` | `import_user_roles()` | `delete_user_roles()` |
| User Role Mapping | `get_user_role_mappings()` | `import_user_role_mappings()` |  |

</details>

### Saving Raw Export or File Data with `output_file`

All export and file-download methods return parsed data in memory (`DataFrame`, `list`/`dict`, `str`, or `bytes` for binary files) without writing to disk by default. When you want to record raw responses on disk at the same time (similar to R's `httr::write_disk`), pass `output_file`:

```python
# Save raw CSV to disk while receiving a pandas DataFrame in memory
records_df = client.export_records(
    format="csv",
    output_file="exports/records.csv",
)

# Download a file as bytes in memory, and optionally save to an explicit file or directory
pdf_bytes = client.export_pdf(allRecords=True, output_file="exports/all_instruments.pdf")
consent_bytes = client.get_file(record="101", field="consent_pdf", output_file="exports/")
```

When `output_file` points to a directory on binary downloads (`get_file()`, `export_pdf()`, `export_file_repository()`), `redcaplite` automatically extracts and sanitizes the filename from REDCap's `Content-Type` / `Content-Disposition` header.

### Customizing CSV Exports with `pd_read_csv_kwargs`

When exporting data in CSV format, `pd_read_csv_kwargs` forwards keyword arguments directly to `pandas.read_csv()` (and `csvDelimiter` / `decimalCharacter` on `export_records()` and `get_report()` are automatically wired to `sep` and `decimal`):

```python
records_df = client.export_records(
    format="csv",
    pd_read_csv_kwargs={"dtype": {"participant_study_id": str}},
)
```

## Contributing

Contributions to `redcaplite` are welcome! Please fork the repository, run `pytest`, and submit a pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
