"""
Workspace client for BV-BRC groups module.

This module provides a simplified interface to the BV-BRC Workspace API.
"""

import logging
from typing import Dict, List, Optional
from .workspace_api import WorkspaceAPI, extract_user_from_token

logger = logging.getLogger(__name__)


class WorkspaceClient:
    """
    Simplified workspace client for groups module operations.
    
    Wraps the WorkspaceAPI to provide a cleaner interface for the groups module.
    """
    
    def __init__(self, token: str, workspace_url: Optional[str] = None):
        """
        Initialize the workspace client.
        
        Args:
            token: Authentication token for BV-BRC
            workspace_url: Optional custom workspace URL
        """
        self.token = token
        self.api = WorkspaceAPI(token=token, workspace_url=workspace_url)
        self.user_id = extract_user_from_token(token)
        
        logger.info(f"Initialized Workspace Client for user: {self.user_id}")
    
    def list_directory(self, path: str, file_types: Optional[List[str]] = None) -> List[Dict]:
        """
        List workspace directory contents.
        
        Args:
            path: Workspace path to list
            file_types: Optional list of file types to filter by
        
        Returns:
            List of file/directory metadata dictionaries
        """
        logger.debug(f"Listing directory: {path} (file_types: {file_types})")
        
        result = self.api.ls(paths=[path], file_types=file_types)
        
        # Handle different result structures:
        # Structure 1: [{path: [[item1], [item2], ...]}]
        # Structure 2: [[items]]
        # Structure 3: [items]
        
        if isinstance(result, list) and len(result) > 0:
            first_item = result[0]
            
            # Check if it's a dict with path as key
            if isinstance(first_item, dict):
                # Extract items from the dict value
                # The dict has one key (the path) with a list of items as value
                for path_key, items_list in first_item.items():
                    if isinstance(items_list, list):
                        logger.debug(f"Found {len(items_list)} items in dict structure")
                        return items_list
                return []
            
            # Check if it's a nested list
            elif isinstance(first_item, list):
                logger.debug(f"Found nested list structure with {len(first_item)} items")
                return first_item
        
        return result if isinstance(result, list) else []
    
    def get_file_metadata(self, path: str) -> Dict:
        """
        Get file metadata.
        
        Args:
            path: Workspace file path
        
        Returns:
            File metadata dictionary
        """
        logger.debug(f"Getting file metadata: {path}")
        return self.api.get_metadata(path)
    
    def download_file(self, path: str, local_path: str) -> str:
        """
        Download file from workspace.
        
        Args:
            path: Workspace file path
            local_path: Local file path to save to
        
        Returns:
            Local file path
        """
        logger.debug(f"Downloading file: {path} -> {local_path}")
        return self.api.download_file(path, local_path)
    
    def create_genome_group(self, genome_ids: List[str], group_path: str) -> Dict:
        """
        Create genome group.
        
        Args:
            genome_ids: List of genome IDs
            group_path: Full workspace path for the group
        
        Returns:
            Creation result dictionary
        """
        logger.info(f"Creating genome group: {group_path} with {len(genome_ids)} genome(s)")
        
        try:
            result = self.api.create_genome_group(
                genome_group_path=group_path,
                genome_ids=genome_ids
            )
            
            logger.info(f"Genome group creation result: {result}")
            
            return {
                "success": True,
                "group_path": group_path,
                "ids_count": len(genome_ids),
                "result": result
            }
        except Exception as e:
            logger.error(f"Failed to create genome group: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "group_path": group_path,
                "ids_count": len(genome_ids)
            }
    
    def create_feature_group(self, feature_ids: List[str], group_path: str) -> Dict:
        """
        Create feature group.
        
        Args:
            feature_ids: List of feature IDs
            group_path: Full workspace path for the group
        
        Returns:
            Creation result dictionary
        """
        logger.info(f"Creating feature group: {group_path} with {len(feature_ids)} feature(s)")
        
        try:
            result = self.api.create_feature_group(
                feature_group_path=group_path,
                feature_ids=feature_ids
            )
            
            logger.info(f"Feature group creation result: {result}")
            
            return {
                "success": True,
                "group_path": group_path,
                "ids_count": len(feature_ids),
                "result": result
            }
        except Exception as e:
            logger.error(f"Failed to create feature group: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "group_path": group_path,
                "ids_count": len(feature_ids)
            }
    
    def close(self):
        """Close the workspace API session."""
        self.api.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

