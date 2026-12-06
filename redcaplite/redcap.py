from __future__ import annotations

from datetime import datetime
import os
from typing import Any, Dict, List, Literal, Mapping, Optional, Iterable, Union

import pandas as pd
import requests

from redcaplite import api
from .api.log import LogType
from .api.record import (
    RecordExportFormat,
    RecordImportFormat,
    RecordType,
    ReturnContent,
)
from .api.utils import ExportFormat, ImportFormat
from .http import Client
from .http.client import TimeoutType

PathLike = Union[str, os.PathLike[str]]
RedcapDataType = Union[pd.DataFrame, List[Dict[str, Any]], str]
ProjectDataType = Union[pd.DataFrame, List[Dict[str, Any]], Dict[str, Any], str]

_METADATA_STRING_COLUMNS = (
    "field_name",
    "form_name",
    "section_header",
    "field_type",
    "field_label",
    "select_choices_or_calculations",
    "field_note",
    "text_validation_type_or_show_slider_number",
    "text_validation_min",
    "text_validation_max",
    "identifier",
    "branching_logic",
    "required_field",
    "custom_alignment",
    "question_number",
    "matrix_group_name",
    "matrix_ranking",
    "field_annotation",
)


def _merge_csv_kwargs(
    pd_read_csv_kwargs: Optional[Mapping[str, Any]],
    *,
    csv_delimiter: Optional[str] = None,
    decimal_character: Optional[str] = None,
) -> Dict[str, Any]:
    merged: Dict[str, Any] = (
        dict(pd_read_csv_kwargs) if pd_read_csv_kwargs is not None else {}
    )
    if (
        csv_delimiter is not None
        and "sep" not in merged
        and "delimiter" not in merged
    ):
        merged["sep"] = csv_delimiter
    if decimal_character is not None and "decimal" not in merged:
        merged["decimal"] = decimal_character
    return merged


class RedcapClient(Client):
    """High-level Python client for interacting with the REDCap API."""

    def __init__(
        self,
        url: str,
        token: str,
        *,
        timeout: TimeoutType = 60.0,
        verify: Union[bool, str] = True,
        session: Optional[requests.Session] = None,
    ) -> None:
        """
        Initialize the RedcapClient.

        Args:
            url: The URL of the REDCap API endpoint (e.g. ``https://redcap.example.edu/api/``).
            token: The project or super API token for authentication.
            timeout: Request timeout in seconds (or ``(connect, read)`` tuple). Defaults to ``60.0``.
            verify: SSL certificate verification boolean or CA bundle path. Defaults to ``True``.
            session: Optional pre-configured ``requests.Session`` instance.
        """
        super().__init__(
            url,
            token,
            timeout=timeout,
            verify=verify,
            session=session,
        )

    # ------------------------------------------------------------------
    # Arms
    # ------------------------------------------------------------------
    def get_arms(
        self,
        arms: Optional[Iterable[int | str]] = None,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export arm definitions from a longitudinal project."""
        return self.post(
            api.get_arms(arms=arms, format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_arms(
        self,
        data: RedcapDataType,
        override: Optional[Literal[0, 1]] = None,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update arms in a longitudinal project."""
        return self.post(api.import_arms(data=data, override=override, format=format))

    def delete_arms(self, arms: Iterable[int | str]) -> int:
        """Delete arms from a longitudinal project."""
        return self.post(api.delete_arms(arms=arms))

    # ------------------------------------------------------------------
    # Data Access Groups (DAGs)
    # ------------------------------------------------------------------
    def get_dags(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export all Data Access Groups (DAGs) for the project."""
        return self.post(
            api.get_dags(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_dags(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update Data Access Groups (DAGs)."""
        return self.post(api.import_dags(data=data, format=format))

    def delete_dags(self, dags: Iterable[str]) -> int:
        """Delete Data Access Groups (DAGs) by unique group name."""
        return self.post(api.delete_dags(dags=dags))

    def switch_dag(self, dag: str) -> None:
        """Switch the current API user's active Data Access Group (pass ``""`` to unassign)."""
        return self.post(api.switch_dag(dag=dag))

    # ------------------------------------------------------------------
    # User-DAG Mappings
    # ------------------------------------------------------------------
    def get_user_dag_mappings(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export user-to-DAG assignments for the project."""
        return self.post(
            api.get_user_dag_mappings(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_user_dag_mappings(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update user-to-DAG assignments."""
        return self.post(api.import_user_dag_mappings(data=data, format=format))

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def get_events(
        self,
        arms: Optional[Iterable[int | str]] = None,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export events for the specified arms (or all arms if omitted)."""
        return self.post(
            api.get_events(arms=arms, format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_events(
        self,
        data: RedcapDataType,
        override: Optional[Literal[0, 1]] = None,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update events in a longitudinal project."""
        return self.post(api.import_events(data=data, override=override, format=format))

    def delete_events(self, events: Iterable[str]) -> int:
        """Delete events from a longitudinal project by unique event name."""
        return self.post(api.delete_events(events=events))

    # ------------------------------------------------------------------
    # Field Names
    # ------------------------------------------------------------------
    def get_field_names(
        self,
        field: Optional[str] = None,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export the project's export/import field names."""
        return self.post(
            api.get_field_names(field=field, format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Files (Record File Upload Fields)
    # ------------------------------------------------------------------
    def get_file(
        self,
        record: str | int,
        field: str,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
        output_file: Optional[PathLike] = None,
    ) -> bytes:
        """
        Download a file from a File Upload field as raw ``bytes``.

        If ``output_file`` is provided, the raw file is also written to disk
        (if ``output_file`` points to a directory, REDCap's filename header is used).
        """
        return self.post(
            api.get_file(
                record=record,
                field=field,
                event=event,
                repeat_instance=repeat_instance,
            ),
            output_file=output_file,
        )

    def import_file(
        self,
        file_path: PathLike,
        record: str | int,
        field: str,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
    ) -> None:
        """Upload a local file into a record's File Upload field."""
        return self.post(
            api.import_file(
                record=record,
                field=field,
                event=event,
                repeat_instance=repeat_instance,
            ),
            file_path=file_path,
        )

    def delete_file(
        self,
        record: str | int,
        field: str,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
    ) -> None:
        """Delete a file from a record's File Upload field."""
        return self.post(
            api.delete_file(
                record=record,
                field=field,
                event=event,
                repeat_instance=repeat_instance,
            )
        )

    # ------------------------------------------------------------------
    # File Repository
    # ------------------------------------------------------------------
    def create_folder_file_repository(
        self,
        name: str,
        folder_id: Optional[int | str] = None,
        dag_id: Optional[int | str] = None,
        role_id: Optional[int | str] = None,
    ) -> List[Dict[str, Any]]:
        """Create a new folder in the project's File Repository."""
        return self.post(
            api.create_folder_file_repository(
                name=name,
                folder_id=folder_id,
                dag_id=dag_id,
                role_id=role_id,
            )
        )

    def list_file_repository(
        self,
        folder_id: Optional[int | str] = None,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """List files and subfolders in the File Repository."""
        return self.post(
            api.list_file_repository(folder_id=folder_id, format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def export_file_repository(
        self,
        doc_id: int | str,
        output_file: Optional[PathLike] = None,
    ) -> bytes:
        """Export a file from the File Repository as raw ``bytes`` (optionally saving to ``output_file``)."""
        return self.post(
            api.export_file_repository(doc_id=doc_id),
            output_file=output_file,
        )

    def import_file_repository(
        self,
        file_path: PathLike,
        folder_id: Optional[int | str] = None,
    ) -> None:
        """Upload a local file into the File Repository."""
        return self.post(
            api.import_file_repository(folder_id=folder_id),
            file_path=file_path,
        )

    def delete_file_repository(self, doc_id: int | str) -> None:
        """Delete a file from the File Repository by ``doc_id``."""
        return self.post(api.delete_file_repository(doc_id=doc_id))

    # ------------------------------------------------------------------
    # Instruments & PDF
    # ------------------------------------------------------------------
    def get_instruments(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export the list of data collection instruments for the project."""
        return self.post(
            api.get_instruments(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def export_pdf(
        self,
        record: Optional[str | int] = None,
        event: Optional[str] = None,
        instrument: Optional[str] = None,
        repeat_instance: Optional[int] = None,
        allRecords: Optional[bool] = None,
        compactDisplay: Optional[bool] = None,
        output_file: Optional[PathLike] = None,
    ) -> bytes:
        """Export data collection instrument(s) as PDF ``bytes`` (optionally saving to ``output_file``)."""
        return self.post(
            api.export_pdf(
                record=record,
                event=event,
                instrument=instrument,
                repeat_instance=repeat_instance,
                allRecords=allRecords,
                compactDisplay=compactDisplay,
            ),
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Form-Event Mappings
    # ------------------------------------------------------------------
    def get_form_event_mappings(
        self,
        arms: Optional[Iterable[int | str]] = None,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export instrument-event mappings for the specified arms."""
        return self.post(
            api.get_form_event_mappings(arms=arms, format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_form_event_mappings(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import instrument-event mappings into a longitudinal project."""
        return self.post(api.import_form_event_mappings(data=data, format=format))

    # ------------------------------------------------------------------
    # Logs
    # ------------------------------------------------------------------
    def get_logs(
        self,
        format: ExportFormat = "csv",
        logtype: Optional[LogType] = None,
        user: Optional[str] = None,
        record: Optional[str] = None,
        dag: Optional[str] = None,
        beginTime: Optional[datetime | str] = None,
        endTime: Optional[datetime | str] = None,
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[pd.DataFrame, List[Dict[str, Any]]]:
        """Export project activity logs."""
        return self.post(
            api.get_logs(
                format=format,
                logtype=logtype,
                user=user,
                record=record,
                dag=dag,
                beginTime=beginTime,
                endTime=endTime,
            ),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Metadata (Data Dictionary)
    # ------------------------------------------------------------------
    def get_metadata(
        self,
        fields: Optional[Iterable[str]] = None,
        forms: Optional[Iterable[str]] = None,
        format: ExportFormat = "csv",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[pd.DataFrame, List[Dict[str, Any]]]:
        """Export project metadata (Data Dictionary)."""
        read_csv_kwargs: Dict[str, Any] = (
            dict(pd_read_csv_kwargs) if pd_read_csv_kwargs is not None else {}
        )
        user_dtypes = read_csv_kwargs.get("dtype", {})
        if isinstance(user_dtypes, Mapping):
            default_dtypes = {col: str for col in _METADATA_STRING_COLUMNS}
            read_csv_kwargs["dtype"] = {**default_dtypes, **dict(user_dtypes)}
        read_csv_kwargs.setdefault("keep_default_na", False)

        return self.post(
            api.get_metadata(fields=fields, forms=forms, format=format),
            pd_read_csv_kwargs=read_csv_kwargs,
            output_file=output_file,
        )

    def import_metadata(
        self,
        data: RedcapDataType,
        format: ImportFormat = "csv",
    ) -> int:
        """Import project metadata (Data Dictionary) and return the imported field count."""
        return self.post(api.import_metadata(data=data, format=format))

    # ------------------------------------------------------------------
    # Project
    # ------------------------------------------------------------------
    def create_project(
        self,
        data: ProjectDataType,
        odm: Optional[str] = None,
        format: ImportFormat = "json",
    ) -> str:
        """Create a new REDCap project (requires Super API Token) and return the new project's API token."""
        return self.post(api.create_project(data=data, odm=odm, format=format))

    def get_project(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[Dict[str, Any], pd.DataFrame]:
        """Export project-level attributes and settings."""
        return self.post(
            api.get_project(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def get_project_xml(
        self,
        returnMetadataOnly: bool = False,
        records: Optional[Iterable[str | int]] = None,
        fields: Optional[Iterable[str]] = None,
        events: Optional[Iterable[str]] = None,
        exportSurveyFields: bool = False,
        exportDataAccessGroups: bool = False,
        filterLogic: Optional[str] = None,
        exportFiles: bool = False,
        output_file: Optional[PathLike] = None,
    ) -> str:
        """Export the project (metadata and optionally records) in CDISC ODM XML format."""
        return self.post(
            api.get_project_xml(
                returnMetadataOnly=returnMetadataOnly,
                records=records,
                fields=fields,
                events=events,
                exportSurveyFields=exportSurveyFields,
                exportDataAccessGroups=exportDataAccessGroups,
                filterLogic=filterLogic,
                exportFiles=exportFiles,
            ),
            output_file=output_file,
        )

    def import_project_settings(
        self,
        data: ProjectDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Update project-level settings and return the count of accepted setting fields."""
        return self.post(api.import_project_settings(data=data, format=format))

    # ------------------------------------------------------------------
    # Records
    # ------------------------------------------------------------------
    def export_records(
        self,
        format: RecordExportFormat = "csv",
        type: RecordType = "flat",
        records: Optional[Iterable[str | int]] = None,
        fields: Optional[Iterable[str]] = None,
        forms: Optional[Iterable[str]] = None,
        events: Optional[Iterable[str]] = None,
        rawOrLabel: Literal["raw", "label"] = "raw",
        rawOrLabelHeaders: Optional[Literal["raw", "label"]] = None,
        exportCheckboxLabel: Optional[bool] = None,
        exportSurveyFields: Optional[bool] = None,
        exportDataAccessGroups: Optional[bool] = None,
        filterLogic: Optional[str] = None,
        dateRangeBegin: Optional[datetime | str] = None,
        dateRangeEnd: Optional[datetime | str] = None,
        csvDelimiter: Optional[str] = None,
        decimalCharacter: Optional[str] = None,
        exportBlankForGrayFormStatus: Optional[bool] = None,
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[pd.DataFrame, List[Dict[str, Any]], str]:
        """Export participant records from the project."""
        read_csv_kwargs = _merge_csv_kwargs(
            pd_read_csv_kwargs,
            csv_delimiter=csvDelimiter,
            decimal_character=decimalCharacter,
        )
        return self.post(
            api.export_records(
                format=format,
                type=type,
                records=records,
                fields=fields,
                forms=forms,
                events=events,
                rawOrLabel=rawOrLabel,
                rawOrLabelHeaders=rawOrLabelHeaders,
                exportCheckboxLabel=exportCheckboxLabel,
                exportSurveyFields=exportSurveyFields,
                exportDataAccessGroups=exportDataAccessGroups,
                filterLogic=filterLogic,
                dateRangeBegin=dateRangeBegin,
                dateRangeEnd=dateRangeEnd,
                csvDelimiter=csvDelimiter,
                decimalCharacter=decimalCharacter,
                exportBlankForGrayFormStatus=exportBlankForGrayFormStatus,
            ),
            pd_read_csv_kwargs=read_csv_kwargs,
            output_file=output_file,
        )

    def import_records(
        self,
        data: ProjectDataType,
        format: RecordImportFormat = "csv",
        type: RecordType = "flat",
        returnContent: ReturnContent = "ids",
        overwriteBehavior: Literal["normal", "overwrite"] = "normal",
        forceAutoNumber: bool = False,
        backgroundProcess: Optional[bool | Literal[0, 1]] = None,
        dateFormat: Optional[Literal["MDY", "DMY", "YMD"]] = None,
        csvDelimiter: Optional[str] = None,
    ) -> Union[List[str], int, Dict[str, bool], None]:
        """Import participant records into the project."""
        return self.post(
            api.import_records(
                data=data,
                format=format,
                type=type,
                overwriteBehavior=overwriteBehavior,
                forceAutoNumber=forceAutoNumber,
                backgroundProcess=backgroundProcess,
                dateFormat=dateFormat,
                csvDelimiter=csvDelimiter,
                returnContent=returnContent,
            )
        )

    def delete_records(
        self,
        records: Iterable[str | int],
        arm: Optional[int | str] = None,
        instrument: Optional[str] = None,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
        delete_logging: Optional[int | str] = None,
    ) -> int:
        """Delete one or more records (or specific event/instrument instances) and return the deleted count."""
        return self.post(
            api.delete_records(
                records=records,
                arm=arm,
                instrument=instrument,
                event=event,
                repeat_instance=repeat_instance,
                delete_logging=delete_logging,
            )
        )

    def rename_record(
        self,
        record: str | int,
        new_record_name: str | int,
        arm: Optional[int | str] = None,
    ) -> None:
        """Rename an existing record ID."""
        return self.post(
            api.rename_record(
                record=record,
                new_record_name=new_record_name,
                arm=arm,
            )
        )

    def generate_next_record_name(
        self,
        output_file: Optional[PathLike] = None,
    ) -> str:
        """Return the next auto-numbered record ID as a string."""
        return self.post(
            api.generate_next_record_name(),
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Repeating Instruments and Events
    # ------------------------------------------------------------------
    def get_repeating_forms_events(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export repeating instruments and events configuration."""
        return self.post(
            api.get_repeating_forms_events(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_repeating_forms_events(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import repeating instruments and events configuration."""
        return self.post(
            api.import_repeating_forms_events(data=data, format=format)
        )

    # ------------------------------------------------------------------
    # Reports
    # ------------------------------------------------------------------
    def get_report(
        self,
        report_id: int | str,
        format: ExportFormat = "csv",
        rawOrLabel: Literal["raw", "label"] = "raw",
        rawOrLabelHeaders: Literal["raw", "label"] = "raw",
        exportCheckboxLabel: bool = False,
        csvDelimiter: str = ",",
        decimalCharacter: Optional[str] = None,
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[pd.DataFrame, List[Dict[str, Any]]]:
        """Export a custom REDCap report by ``report_id``."""
        read_csv_kwargs = _merge_csv_kwargs(
            pd_read_csv_kwargs,
            csv_delimiter=csvDelimiter,
            decimal_character=decimalCharacter,
        )
        return self.post(
            api.get_report(
                report_id=report_id,
                format=format,
                rawOrLabel=rawOrLabel,
                rawOrLabelHeaders=rawOrLabelHeaders,
                exportCheckboxLabel=exportCheckboxLabel,
                csvDelimiter=csvDelimiter,
                decimalCharacter=decimalCharacter,
            ),
            pd_read_csv_kwargs=read_csv_kwargs,
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Version
    # ------------------------------------------------------------------
    def get_version(self, output_file: Optional[PathLike] = None) -> str:
        """Return the REDCap instance version string."""
        return self.post(api.get_version(), output_file=output_file)

    # ------------------------------------------------------------------
    # Surveys
    # ------------------------------------------------------------------
    def get_survey_link(
        self,
        record: str | int,
        instrument: str,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
        output_file: Optional[PathLike] = None,
    ) -> str:
        """Export the unique survey link URL for a record and instrument."""
        return self.post(
            api.get_survey_link(
                record=record,
                instrument=instrument,
                event=event,
                repeat_instance=repeat_instance,
            ),
            output_file=output_file,
        )

    def get_participant_list(
        self,
        instrument: str,
        event: Optional[str] = None,
        format: ExportFormat = "csv",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[pd.DataFrame, List[Dict[str, Any]]]:
        """Export the survey participant list for an instrument."""
        return self.post(
            api.get_participant_list(
                instrument=instrument,
                event=event,
                format=format,
            ),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def get_survey_queue_link(
        self,
        record: str | int,
        output_file: Optional[PathLike] = None,
    ) -> str:
        """Export the unique Survey Queue URL for a record."""
        return self.post(
            api.get_survey_queue_link(record=record),
            output_file=output_file,
        )

    def get_survey_return_code(
        self,
        record: str | int,
        instrument: str,
        event: Optional[str] = None,
        repeat_instance: Optional[int] = None,
        output_file: Optional[PathLike] = None,
    ) -> str:
        """Export the survey return code for a record and instrument."""
        return self.post(
            api.get_survey_return_code(
                record=record,
                instrument=instrument,
                event=event,
                repeat_instance=repeat_instance,
            ),
            output_file=output_file,
        )

    # ------------------------------------------------------------------
    # Users, User Roles, and User-Role Mappings
    # ------------------------------------------------------------------
    def get_users(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export all users and their privileges in the project."""
        return self.post(
            api.get_users(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_users(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update project users and privileges."""
        return self.post(api.import_users(data=data, format=format))

    def delete_users(self, users: Iterable[str]) -> int:
        """Delete users from the project by username."""
        return self.post(api.delete_users(users=users))

    def get_user_roles(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export all user roles defined in the project."""
        return self.post(
            api.get_user_roles(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_user_roles(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update user roles in the project."""
        return self.post(api.import_user_roles(data=data, format=format))

    def delete_user_roles(self, roles: Iterable[str | int]) -> int:
        """Delete user roles from the project by unique role name."""
        return self.post(api.delete_user_roles(roles=roles))

    def get_user_role_mappings(
        self,
        format: ExportFormat = "json",
        pd_read_csv_kwargs: Optional[Mapping[str, Any]] = None,
        output_file: Optional[PathLike] = None,
    ) -> Union[List[Dict[str, Any]], pd.DataFrame]:
        """Export all user-to-role assignments in the project."""
        return self.post(
            api.get_user_role_mappings(format=format),
            pd_read_csv_kwargs=pd_read_csv_kwargs,
            output_file=output_file,
        )

    def import_user_role_mappings(
        self,
        data: RedcapDataType,
        format: ImportFormat = "json",
    ) -> int:
        """Import or update user-to-role assignments in the project."""
        return self.post(api.import_user_role_mappings(data=data, format=format))
