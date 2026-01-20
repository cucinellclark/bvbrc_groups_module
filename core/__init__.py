"""
Core functionality for BV-BRC groups module.
"""

from .workspace_query import (
    query_job_results,
    identify_service_type,
    get_job_result_structure
)
from .file_metadata import (
    get_file_metadata,
    list_job_output_files,
    identify_relevant_files
)
from .file_downloader import (
    download_file,
    download_job_files,
    cleanup_local_files
)
from .service_parsers import (
    parse_job_outputs,
    get_parser_for_service
)
from .group_creator import (
    create_genome_group,
    create_feature_group,
    validate_genome_ids,
    validate_feature_ids
)

__all__ = [
    "query_job_results",
    "identify_service_type",
    "get_job_result_structure",
    "get_file_metadata",
    "list_job_output_files",
    "identify_relevant_files",
    "download_file",
    "download_job_files",
    "cleanup_local_files",
    "parse_job_outputs",
    "get_parser_for_service",
    "create_genome_group",
    "create_feature_group",
    "validate_genome_ids",
    "validate_feature_ids",
]

