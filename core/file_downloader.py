"""
File downloader for workspace files.

This module handles Step 3 of the workflow: downloading specific files from
workspace to analyze them locally.
"""

import logging
from typing import Dict, List
from pathlib import Path
import shutil
from ..utils.workspace_client import WorkspaceClient

logger = logging.getLogger(__name__)


def download_file(
    file_path: str,
    local_path: str,
    token: str
) -> str:
    """
    Download a single file from workspace.
    
    Args:
        file_path: Workspace file path
        local_path: Local file path to save to
        token: Authentication token
    
    Returns:
        Local file path
    """
    logger.debug(f"Downloading: {file_path} -> {local_path}")
    
    # Create parent directory if needed
    local_path_obj = Path(local_path)
    local_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    client = WorkspaceClient(token=token)
    result = client.download_file(file_path, local_path)
    
    # Verify file was downloaded
    if local_path_obj.exists():
        size = local_path_obj.stat().st_size
        logger.debug(f"Downloaded {size} bytes to {local_path}")
    else:
        logger.warning(f"File not found after download: {local_path}")
    
    return local_path


def download_job_files(
    job_result_path: str,
    file_paths: List[str],
    output_dir: str,
    token: str
) -> Dict[str, str]:
    """
    Download multiple files from a job result.
    
    Creates a local directory structure mirroring the workspace structure.
    
    Args:
        job_result_path: Workspace path to job result
        file_paths: List of workspace file paths to download
        output_dir: Local output directory
        token: Authentication token
    
    Returns:
        Dictionary mapping workspace_path -> local_path
    """
    logger.info(f"Downloading {len(file_paths)} files to {output_dir}")
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    downloaded_files = {}
    
    for i, file_path in enumerate(file_paths, 1):
        logger.debug(f"Downloading file {i}/{len(file_paths)}: {file_path}")
        
        try:
            # Create local path that mirrors workspace structure
            # Extract filename from path
            filename = file_path.split("/")[-1]
            
            # Create subdirectory based on parent path to avoid name collisions
            # Hash the parent path to create a unique subdirectory
            import hashlib
            parent_path = "/".join(file_path.split("/")[:-1])
            path_hash = hashlib.md5(parent_path.encode()).hexdigest()[:8]
            
            local_dir = output_path / path_hash
            local_dir.mkdir(parents=True, exist_ok=True)
            
            local_path = str(local_dir / filename)
            
            # Download the file
            result_path = download_file(
                file_path=file_path,
                local_path=local_path,
                token=token
            )
            
            downloaded_files[file_path] = result_path
            logger.info(f"Downloaded: {filename} -> {result_path}")
            
        except Exception as e:
            logger.error(f"Failed to download {file_path}: {e}", exc_info=True)
            # Continue with other files
            continue
    
    logger.info(f"Successfully downloaded {len(downloaded_files)}/{len(file_paths)} files")
    return downloaded_files


def cleanup_local_files(local_paths: List[str]) -> None:
    """
    Remove temporary downloaded files.
    
    Args:
        local_paths: List of local file or directory paths to remove
    """
    logger.info(f"Cleaning up {len(local_paths)} path(s)")
    
    for path_str in local_paths:
        try:
            path = Path(path_str)
            
            if path.is_dir():
                shutil.rmtree(path)
                logger.debug(f"Removed directory: {path}")
            elif path.is_file():
                path.unlink()
                logger.debug(f"Removed file: {path}")
            else:
                logger.debug(f"Path does not exist: {path}")
                
        except Exception as e:
            logger.warning(f"Failed to remove {path_str}: {e}")
    
    logger.info("Cleanup complete")

