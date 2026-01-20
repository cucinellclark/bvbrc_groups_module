"""
Workspace query functionality for discovering job results.

This module handles Step 1 of the workflow: querying the workspace to discover
job results and identifying service types.
"""

import logging
from typing import Dict, List, Optional
from pathlib import Path
from ..utils.workspace_client import WorkspaceClient
from ..utils.config import get_api_service_name, SERVICE_OUTPUTS

logger = logging.getLogger(__name__)


def query_job_results(
    workspace_path: str,
    token: str
) -> List[Dict]:
    """
    Query the workspace to discover job results given a workspace path.
    
    Args:
        workspace_path: Workspace path containing job results
        token: Authentication token
    
    Returns:
        List of job result directories with metadata
    """
    logger.info(f"Querying workspace path: {workspace_path}")
    
    client = WorkspaceClient(token=token)
    
    # List the workspace path
    items = client.list_directory(workspace_path)
    logger.info(f"Found {len(items)} items in workspace")
    
    job_results = []
    
    for item in items:
        # Parse item metadata
        if isinstance(item, list):
            # Item is in array format [name, type, path, ...]
            name = item[0] if len(item) > 0 else ""
            item_type = item[1] if len(item) > 1 else ""
            item_path = item[2] + name if len(item) > 2 else ""
        elif isinstance(item, dict):
            # Item is in dict format
            name = item.get("name", "")
            item_type = item.get("type", "")
            item_path = item.get("path", "") + name
        else:
            logger.warning(f"Unknown item format: {item}")
            continue
        
        # Look for folder items (job results are typically folders)
        if item_type == "folder":
            logger.debug(f"Found folder: {name} at {item_path}")
            job_results.append({
                "name": name,
                "path": item_path,
                "type": item_type
            })
        
        # Also check for hidden folders starting with '.' (like .output_file)
        if name.startswith(".") and item_type == "folder":
            logger.debug(f"Found hidden folder: {name} at {item_path}")
            job_results.append({
                "name": name,
                "path": item_path,
                "type": item_type,
                "hidden": True
            })
    
    logger.info(f"Found {len(job_results)} potential job result folders")
    return job_results


def identify_service_type(
    job_result_path: str,
    token: str
) -> Optional[str]:
    """
    Identify the service type for a job result directory.
    
    First tries to extract app_id from job result metadata.
    Falls back to examining directory structure and output files if metadata doesn't contain app_id.
    
    Args:
        job_result_path: Path to job result directory
        token: Authentication token
    
    Returns:
        Service type (API name) or None if unknown
    """
    logger.debug(f"Identifying service type for: {job_result_path}")
    
    client = WorkspaceClient(token=token)
    
    try:
        # First, try to get app_id from job result metadata
        logger.debug("Attempting to extract app_id from job result metadata...")
        metadata = client.get_file_metadata(job_result_path)
        
        if metadata and metadata.get("type") == "job_result":
            app_id = metadata.get("app_id")
            if app_id:
                logger.info(f"Identified service type from metadata app_id: {app_id}")
                return app_id
            else:
                logger.debug("No app_id found in job result metadata")
        
        # Fallback: Examine directory structure and output files
        logger.debug("Falling back to file-based service identification...")
        
        # List the contents of the job result directory
        items = client.list_directory(job_result_path)
        
        # Extract file names
        file_names = []
        for item in items:
            if isinstance(item, list):
                name = item[0] if len(item) > 0 else ""
            elif isinstance(item, dict):
                name = item.get("name", "")
            else:
                continue
            file_names.append(name)
        
        logger.debug(f"Files in job result: {file_names}")
        
        # Check against service output patterns
        for service_name, output_patterns in SERVICE_OUTPUTS.items():
            matches = 0
            total_patterns = len(output_patterns)
            
            for output_key, pattern in output_patterns.items():
                # Simple pattern matching (*.extension or */filename)
                if pattern.startswith("*"):
                    # Pattern like *.gbk or *.json
                    extension = pattern.replace("*", "").replace(".", "")
                    if any(f.endswith(f".{extension}") for f in file_names):
                        matches += 1
                elif "/" in pattern:
                    # Pattern like */genome.gto
                    filename = pattern.split("/")[-1]
                    # Check if any directory contains this file
                    # For now, just check if the pattern filename appears
                    if filename in file_names or any(filename in f for f in file_names):
                        matches += 1
                else:
                    # Exact match
                    if pattern in file_names:
                        matches += 1
            
            # If we match more than half the patterns, consider it a match
            if matches > 0 and matches >= total_patterns * 0.5:
                logger.info(f"Identified service type from files: {service_name} (matched {matches}/{total_patterns} patterns)")
                return service_name
        
        # If no service type identified, log warning
        logger.warning(f"Could not identify service type for {job_result_path}")
        logger.debug(f"Files found: {file_names}")
        return None
        
    except Exception as e:
        logger.error(f"Error identifying service type: {e}", exc_info=True)
        return None


def get_job_result_structure(
    workspace_path: str,
    token: str
) -> Dict[str, List[str]]:
    """
    Recursively explore workspace path and build structure mapping service types
    to job result paths.
    
    Args:
        workspace_path: Workspace path to explore
        token: Authentication token
    
    Returns:
        Dictionary mapping service_type -> list of job result paths
        Example: {
            "GenomeAnnotation": ["/user/home/job1", "/user/home/job2"],
            "GenomeAssembly2": ["/user/home/job3"]
        }
    """
    logger.info(f"Building job result structure for: {workspace_path}")
    
    structure = {}
    
    # Query job results in the workspace path
    job_results = query_job_results(
        workspace_path=workspace_path,
        token=token
    )
    
    # Identify service type for each job result
    for job_result in job_results:
        job_path = job_result["path"]
        
        # Try to identify service type
        service_type = identify_service_type(
            job_result_path=job_path,
            token=token
        )
        
        if service_type:
            if service_type not in structure:
                structure[service_type] = []
            structure[service_type].append(job_path)
            logger.debug(f"Added {job_path} to {service_type}")
        else:
            logger.debug(f"Skipping {job_path} (unknown service type)")
    
    # Log summary
    logger.info(f"Job result structure:")
    for service_type, paths in structure.items():
        logger.info(f"  {service_type}: {len(paths)} job(s)")
    
    return structure


def get_job_result_info(
    job_result_path: str,
    token: str
) -> Optional[Dict[str, any]]:
    """
    Get app_id and list of files from a job result path.
    
    Verifies that the path is a job_result and terminates gracefully if not.
    
    Args:
        job_result_path: Path to job result directory
        token: Authentication token
    
    Returns:
        Dictionary with 'app_id' and 'files' keys, or None if not a job_result
        Example: {
            "app_id": "GenomeAnnotation",
            "files": ["file1.gbk", "file2.json", ...]
        }
    """
    logger.info(f"Getting job result info for: {job_result_path}")
    
    client = WorkspaceClient(token=token)
    
    try:
        # Get metadata to verify this is a job_result
        metadata = client.get_file_metadata(job_result_path)
        
        if not metadata:
            logger.warning(f"No metadata found for path: {job_result_path}")
            return None
        
        # Check if it's a job_result type
        item_type = metadata.get("type", "")
        if item_type != "job_result":
            logger.warning(f"Path is not a job_result (type: {item_type}): {job_result_path}")
            return None
        
        # Extract app_id
        app_id = metadata.get("app_id")
        if not app_id:
            logger.warning(f"No app_id found in job result metadata: {job_result_path}")
            # Still return files even if app_id is missing
        
        # Construct hidden directory path (files are in .{job_result_name} directory)
        path_parts = job_result_path.rstrip('/').split('/')
        if len(path_parts) > 0:
            job_result_name = path_parts[-1]
            parent_path = '/'.join(path_parts[:-1])
            hidden_dir_path = f"{parent_path}/.{job_result_name}"
        else:
            logger.error(f"Could not parse job result path: {job_result_path}")
            return None
        
        logger.debug(f"Listing files from hidden directory: {hidden_dir_path}")
        
        # List all files in the hidden directory
        try:
            items = client.list_directory(hidden_dir_path)
        except Exception as e:
            logger.warning(f"Could not list hidden directory {hidden_dir_path}: {e}")
            # Fallback: try listing the job_result directory itself
            logger.debug("Falling back to listing job_result directory")
            items = client.list_directory(job_result_path)
        
        files = []
        for item in items:
            if isinstance(item, list):
                name = item[0] if len(item) > 0 else ""
                item_type = item[1] if len(item) > 1 else ""
            elif isinstance(item, dict):
                name = item.get("name", "")
                item_type = item.get("type", "")
            else:
                continue
            
            # Include both files and directories in the list
            files.append(name)
        
        logger.info(f"Found app_id: {app_id}, files: {len(files)}")
        
        return {
            "app_id": app_id,
            "files": files
        }
        
    except Exception as e:
        logger.error(f"Error getting job result info: {e}", exc_info=True)
        return None

