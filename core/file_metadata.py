"""
File metadata retrieval for job results.

This module handles Step 2 of the workflow: retrieving file metadata for
workspace files in job result paths.
"""

import logging
from typing import Dict, List, Optional
import fnmatch
from ..utils.workspace_client import WorkspaceClient
from ..utils.config import (
    get_service_output_files,
    get_required_files_for_group,
    SERVICE_OUTPUTS
)

logger = logging.getLogger(__name__)


def get_file_metadata(
    file_path: str,
    token: str
) -> Dict:
    """
    Get file metadata from workspace.
    
    Args:
        file_path: Workspace file path
        token: Authentication token
    
    Returns:
        File metadata dictionary
    """
    logger.debug(f"Getting metadata for: {file_path}")
    
    client = WorkspaceClient(token=token)
    metadata = client.get_file_metadata(file_path)
    
    return metadata


def list_job_output_files(
    job_result_path: str,
    service_type: str,
    token: str
) -> List[Dict]:
    """
    Get list of all output files in job result directory.
    
    Filters for relevant output files based on service type using the
    service_outputs.json configuration.
    
    Args:
        job_result_path: Path to job result directory
        service_type: Service type (API name)
        token: Authentication token
    
    Returns:
        List of file metadata dictionaries
    """
    logger.info(f"Listing output files for {service_type} job: {job_result_path}")
    
    client = WorkspaceClient(token=token)
    
    # Get expected output patterns for this service
    output_patterns = get_service_output_files(service_type)
    logger.debug(f"Expected output patterns: {output_patterns}")
    
    # Construct hidden directory path (files are in .{job_result_name} directory)
    path_parts = job_result_path.rstrip('/').split('/')
    if len(path_parts) > 0:
        job_result_name = path_parts[-1]
        parent_path = '/'.join(path_parts[:-1])
        hidden_dir_path = f"{parent_path}/.{job_result_name}"
    else:
        logger.error(f"Could not parse job result path: {job_result_path}")
        return []
    
    logger.debug(f"Listing files from hidden directory: {hidden_dir_path}")
    
    # List all files in the hidden directory
    try:
        all_items = client.list_directory(hidden_dir_path)
    except Exception as e:
        logger.warning(f"Could not list hidden directory {hidden_dir_path}: {e}")
        # Fallback: try listing the job_result directory itself
        logger.debug("Falling back to listing job_result directory")
        all_items = client.list_directory(job_result_path)
    
    output_files = []
    
    # Parse each item
    for item in all_items:
        if isinstance(item, list):
            name = item[0] if len(item) > 0 else ""
            item_type = item[1] if len(item) > 1 else ""
            item_path = item[2] + name if len(item) > 2 else ""
        elif isinstance(item, dict):
            name = item.get("name", "")
            item_type = item.get("type", "")
            item_path = item.get("path", "") + name
        else:
            continue
        
        # Check if this file matches any output pattern
        for output_key, pattern in output_patterns.items():
            if _matches_pattern(name, pattern):
                output_files.append({
                    "name": name,
                    "path": item_path,
                    "type": item_type,
                    "output_key": output_key
                })
                logger.debug(f"Found output file: {name} (type: {output_key})")
                break
        
        # Also check for hidden folders (like .output_file)
        if name.startswith(".") and item_type == "folder":
            # List contents of hidden folder
            try:
                hidden_items = client.list_directory(item_path)
                for hidden_item in hidden_items:
                    if isinstance(hidden_item, list):
                        h_name = hidden_item[0] if len(hidden_item) > 0 else ""
                        h_type = hidden_item[1] if len(hidden_item) > 1 else ""
                        h_path = hidden_item[2] + h_name if len(hidden_item) > 2 else ""
                    elif isinstance(hidden_item, dict):
                        h_name = hidden_item.get("name", "")
                        h_type = hidden_item.get("type", "")
                        h_path = hidden_item.get("path", "") + h_name
                    else:
                        continue
                    
                    # Check if this file matches any output pattern
                    for output_key, pattern in output_patterns.items():
                        if _matches_pattern(h_name, pattern):
                            output_files.append({
                                "name": h_name,
                                "path": h_path,
                                "type": h_type,
                                "output_key": output_key,
                                "in_hidden_folder": True
                            })
                            logger.debug(f"Found output file in hidden folder: {h_name}")
                            break
            except Exception as e:
                logger.warning(f"Could not list hidden folder {item_path}: {e}")
    
    logger.info(f"Found {len(output_files)} output files")
    return output_files


def identify_relevant_files(
    job_result_path: str,
    service_type: str,
    group_type: str,
    token: str
) -> List[str]:
    """
    Identify which files are needed for group creation.
    
    Args:
        job_result_path: Path to job result directory
        service_type: Service type (API name)
        group_type: "genome" or "feature"
        token: Authentication token
    
    Returns:
        List of file paths to download
    """
    logger.info(f"Identifying relevant files for {group_type} group from {service_type}")
    
    # Get list of all output files
    output_files = list_job_output_files(
        job_result_path=job_result_path,
        service_type=service_type,
        token=token
    )
    
    # Get required file types for this service and group type
    required_file_types = get_required_files_for_group(service_type, group_type)
    logger.debug(f"Required file types: {required_file_types}")
    
    if not required_file_types:
        logger.warning(f"No required file types defined for {service_type} + {group_type}")
        # Return all output files as fallback
        return [f["path"] for f in output_files]
    
    # Filter output files for required types
    relevant_files = []
    for file_info in output_files:
        output_key = file_info.get("output_key")
        if output_key in required_file_types:
            relevant_files.append(file_info["path"])
            logger.debug(f"Selected file: {file_info['name']} (type: {output_key})")
    
    logger.info(f"Identified {len(relevant_files)} relevant files")
    return relevant_files


def _matches_pattern(filename: str, pattern: str) -> bool:
    """
    Check if filename matches a pattern.
    
    Patterns can be:
    - *.extension (e.g., *.gbk)
    - */filename (e.g., */genome.gto)
    - exact filename
    
    Args:
        filename: File name to check
        pattern: Pattern to match against
    
    Returns:
        True if filename matches pattern
    """
    # Handle patterns with directory separators
    if "/" in pattern:
        # Pattern like */genome.gto - just check the filename part
        pattern_filename = pattern.split("/")[-1]
        return fnmatch.fnmatch(filename, pattern_filename)
    
    # Handle wildcard patterns
    if "*" in pattern:
        return fnmatch.fnmatch(filename, pattern)
    
    # Exact match
    return filename == pattern

