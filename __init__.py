"""
BV-BRC Groups Module

This module enables automatic creation of genome or feature groups from 
job results stored in the BV-BRC workspace.
"""

from .core.workspace_query import (
    query_job_results,
    identify_service_type,
    get_job_result_structure,
    get_job_result_info
)
from .core.file_metadata import (
    get_file_metadata,
    list_job_output_files,
    identify_relevant_files
)
from .core.file_downloader import (
    download_file,
    download_job_files,
    cleanup_local_files
)
from .core.service_parsers import (
    parse_job_outputs,
    get_parser_for_service
)
from .parsers import get_parser
from .core.group_creator import (
    create_genome_group,
    create_feature_group,
    validate_genome_ids,
    validate_feature_ids
)

import logging
from typing import Dict, List, Optional, Union
from pathlib import Path
import tempfile

__version__ = "0.1.0"

# Set up logging
logger = logging.getLogger(__name__)


def create_groups_from_job_results(
    job_result_paths: Union[str, List[str]],
    group_type: str,
    group_name: str,
    service_type: Optional[str] = None,
    token: Optional[str] = None,
    output_group_path: Optional[str] = None
) -> Dict:
    """
    Main entry point for creating groups from job results.
    
    Steps:
    1. Process each job result path (or query workspace if single path provided)
    2. Identify service types (or filter by provided service_type)
    3. For each job result:
       a. Get file metadata
       b. Identify relevant files
       c. Download files
       d. Parse files to extract IDs
    4. Aggregate all IDs
    5. Create group
    
    Args:
        job_result_paths: Single workspace path (str) or list of job result paths (List[str]).
                          If a single string is provided, it can be either:
                          - A job result path (will be processed directly)
                          - A workspace directory (will query for job results within it)
        group_type: "genome" or "feature"
        group_name: Name for the group to create
        service_type: Optional service type filter (e.g., "GenomeAnnotation")
        token: Authentication token
        output_group_path: Optional full path for group (default: /{user}/home/Genome Groups/{group_name})
    
    Returns:
        Dictionary with creation result and statistics:
        {
            "success": bool,
            "group_name": str,
            "group_path": str,
            "ids_count": int,
            "ids": List[str],
            "jobs_processed": int,
            "jobs_skipped": int,
            "errors": List[str],
            "statistics": Dict
        }
    """
    # Normalize input: convert single string to list
    if isinstance(job_result_paths, str):
        job_result_paths = [job_result_paths]
    
    logger.info(f"Starting group creation from {len(job_result_paths)} job result path(s)")
    logger.info(f"Group type: {group_type}, Group name: {group_name}")
    if service_type:
        logger.info(f"Filtering for service type: {service_type}")
    
    # Validate inputs
    if group_type not in ["genome", "feature"]:
        error_msg = f"Invalid group_type: {group_type}. Must be 'genome' or 'feature'"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0,
            "jobs_processed": 0
        }
    
    # Step 1: Process job result paths
    logger.info("=" * 60)
    logger.info("STEP 1: Processing job result paths")
    logger.info("=" * 60)
    
    # Validate all paths are job results
    invalid_paths = []
    jobs_without_app_id = []
    job_structure = {}
    
    for path in job_result_paths:
        # Check if this path is a job_result
        job_info = get_job_result_info(path, token)
        
        if not job_info:
            # Path is not a job_result
            invalid_paths.append(path)
            logger.error(f"Path is not a job_result: {path}")
            continue
        
        # Check if job_result has an app_id
        app_id = job_info.get("app_id")
        if not app_id:
            jobs_without_app_id.append(path)
            logger.error(f"Job result has no app_id: {path}")
            continue
        
        # Valid job_result with app_id
        if app_id not in job_structure:
            job_structure[app_id] = []
        job_structure[app_id].append(path)
        logger.info(f"Found job_result: {path} (App ID: {app_id})")
    
    # Terminate gracefully if any paths are invalid
    if invalid_paths:
        error_msg = f"The following paths are not job results: {', '.join(invalid_paths)}"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0,
            "jobs_processed": 0,
            "invalid_paths": invalid_paths
        }
    
    # Terminate gracefully if any job results lack app_id
    if jobs_without_app_id:
        error_msg = f"The following job results have no app_id: {', '.join(jobs_without_app_id)}"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0,
            "jobs_processed": 0,
            "jobs_without_app_id": jobs_without_app_id
        }
    
    if not job_structure:
        error_msg = "No valid job results found in provided paths"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0,
            "jobs_processed": 0
        }
    
    logger.info(f"Found {len(job_structure)} service type(s) across all paths")
    for svc_type, paths in job_structure.items():
        logger.info(f"  {svc_type}: {len(paths)} job(s)")
    
    # Filter by service type if specified
    if service_type:
        if service_type in job_structure:
            job_structure = {service_type: job_structure[service_type]}
            logger.info(f"Filtered to service type: {service_type}")
        else:
            error_msg = f"No job results found for service type: {service_type}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "group_name": group_name,
                "ids_count": 0,
                "jobs_processed": 0
            }
    
    # Check for parser availability for each service type
    for svc_type in list(job_structure.keys()):
        parser = get_parser(svc_type)
        if not parser:
            error_msg = f"Parser has not been implemented yet for service type: {svc_type}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "group_name": group_name,
                "ids_count": 0,
                "jobs_processed": 0
            }
    
    # Aggregate all IDs from all jobs
    all_ids = []
    jobs_processed = 0
    jobs_skipped = 0
    errors = []
    
    # Create temporary directory for downloads
    temp_dir = Path(tempfile.mkdtemp(prefix="bvbrc_groups_"))
    logger.info(f"Created temporary directory: {temp_dir}")
    
    try:
        # Process each service type
        for svc_type, job_paths in job_structure.items():
            logger.info(f"\nProcessing service type: {svc_type}")
            logger.info(f"Found {len(job_paths)} job(s) to process")
            
            # Process each job result
            for job_path in job_paths:
                logger.info(f"\n  Processing job: {job_path}")
                
                try:
                    # Step 2: Get file metadata
                    logger.info("  STEP 2: Getting file metadata")
                    relevant_files = identify_relevant_files(
                        job_result_path=job_path,
                        service_type=svc_type,
                        group_type=group_type,
                        token=token
                    )
                    logger.info(f"  Found {len(relevant_files)} relevant file(s)")
                    
                    if not relevant_files:
                        logger.warning(f"  No relevant files found for {job_path}, skipping")
                        jobs_skipped += 1
                        continue
                    
                    # Step 3: Download files
                    logger.info("  STEP 3: Downloading files")
                    local_files = download_job_files(
                        job_result_path=job_path,
                        file_paths=relevant_files,
                        output_dir=str(temp_dir),
                        token=token
                    )
                    logger.info(f"  Downloaded {len(local_files)} file(s)")
                    for ws_path, local_path in local_files.items():
                        logger.info(f"    {ws_path} -> {local_path}")
                    
                    # Step 4: Parse files to extract IDs
                    logger.info("  STEP 4: Parsing files to extract IDs")
                    job_ids = parse_job_outputs(
                        service_type=svc_type,
                        local_files=local_files,
                        group_type=group_type
                    )
                    logger.info(f"  Extracted {len(job_ids)} ID(s)")
                    
                    if job_ids:
                        all_ids.extend(job_ids)
                        jobs_processed += 1
                    else:
                        logger.warning(f"  No IDs extracted from {job_path}")
                        jobs_skipped += 1
                    
                except Exception as e:
                    error_msg = f"Error processing job {job_path}: {str(e)}"
                    logger.error(error_msg, exc_info=True)
                    errors.append(error_msg)
                    jobs_skipped += 1
        
        # Remove duplicates and validate IDs
        logger.info("\n" + "=" * 60)
        logger.info("STEP 4.5: Validating and deduplicating IDs")
        logger.info("=" * 60)
        
        unique_ids = list(set(all_ids))
        logger.info(f"Total IDs before deduplication: {len(all_ids)}")
        logger.info(f"Unique IDs: {len(unique_ids)}")
        
        if group_type == "genome":
            valid_ids, invalid_ids = validate_genome_ids(unique_ids)
        else:
            valid_ids, invalid_ids = validate_feature_ids(unique_ids)
        
        logger.info(f"Valid IDs: {len(valid_ids)}")
        if invalid_ids:
            logger.warning(f"Invalid IDs found: {len(invalid_ids)}")
            for inv_id in invalid_ids[:10]:  # Log first 10
                logger.warning(f"  Invalid ID: {inv_id}")
        
        if not valid_ids:
            error_msg = "No valid IDs found to create group"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "group_name": group_name,
                "ids_count": 0,
                "jobs_processed": jobs_processed,
                "jobs_skipped": jobs_skipped,
                "errors": errors
            }
        
        # Step 5: Create group
        logger.info("\n" + "=" * 60)
        logger.info("STEP 5: Creating group in workspace")
        logger.info("=" * 60)
        
        if group_type == "genome":
            result = create_genome_group(
                genome_ids=valid_ids,
                group_name=group_name,
                group_path=output_group_path,
                token=token
            )
        else:
            result = create_feature_group(
                feature_ids=valid_ids,
                group_name=group_name,
                group_path=output_group_path,
                token=token
            )
        
        logger.info("Group creation complete")
        logger.info(f"Success: {result.get('success', False)}")
        logger.info(f"Group path: {result.get('group_path', 'N/A')}")
        
        # Add statistics
        result.update({
            "jobs_processed": jobs_processed,
            "jobs_skipped": jobs_skipped,
            "errors": errors,
            "statistics": {
                "total_ids_extracted": len(all_ids),
                "unique_ids": len(unique_ids),
                "valid_ids": len(valid_ids),
                "invalid_ids": len(invalid_ids)
            }
        })
        
        return result
        
    finally:
        # Cleanup temporary files
        logger.info("\nCleaning up temporary files")
        logger.info(f"Files were downloaded to: {temp_dir}")
        try:
            cleanup_local_files([str(temp_dir)])
            logger.info("Cleanup complete")
        except Exception as e:
            logger.warning(f"Failed to cleanup temporary files: {e}")


__all__ = [
    "create_groups_from_job_results",
    "query_job_results",
    "identify_service_type",
    "get_job_result_structure",
    "get_job_result_info",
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

