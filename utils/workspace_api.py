"""
Direct BV-BRC Workspace API client.

This module provides direct access to the BV-BRC Workspace API without
requiring the MCP server.
"""

import requests
import json
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


class WorkspaceAPI:
    """
    Client for BV-BRC Workspace JSON-RPC API.
    
    Makes direct JSON-RPC calls to the workspace service.
    """
    
    # BV-BRC Workspace API endpoint
    WORKSPACE_URL = "https://p3.theseed.org/services/Workspace"
    
    def __init__(self, token: str, workspace_url: Optional[str] = None):
        """
        Initialize the workspace API client.
        
        Args:
            token: Authentication token for BV-BRC
            workspace_url: Optional custom workspace URL (defaults to BV-BRC)
        """
        self.token = token
        self.workspace_url = workspace_url or self.WORKSPACE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/jsonrpc+json',
            'Authorization': token
        })
        
        logger.info(f"Initialized Workspace API client: {self.workspace_url}")
    
    def _call(self, method: str, params: Any, request_id: int = 1) -> Any:
        """
        Make a JSON-RPC call to the workspace API.
        
        Args:
            method: RPC method name (e.g., "Workspace.ls")
            params: Parameters for the method
            request_id: Request ID for JSON-RPC
        
        Returns:
            Result from API call
        
        Raises:
            Exception: If API call fails
        """
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "id": request_id,
            "params": params
        }
        
        logger.debug(f"Calling {method} with params: {params}")
        
        try:
            response = self.session.post(
                self.workspace_url,
                data=json.dumps(payload),
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Check for JSON-RPC errors
            if isinstance(result, dict) and "error" in result:
                error_msg = result['error']
                logger.error(f"JSON-RPC error: {error_msg}")
                raise Exception(f"Workspace API error: {error_msg}")
            
            # Return the result field
            if isinstance(result, dict):
                return result.get("result", {})
            return result
            
        except requests.RequestException as e:
            logger.error(f"HTTP request failed: {e}", exc_info=True)
            raise Exception(f"Failed to call {method}: {e}")
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}", exc_info=True)
            raise Exception(f"Invalid JSON response from {method}: {e}")
    
    def ls(self, paths: List[str], file_types: Optional[List[str]] = None, recursive: bool = False) -> List:
        """
        List workspace directory contents.
        
        Args:
            paths: List of workspace paths to list
            file_types: Optional file type filter (e.g., ['folder', 'contigs'])
            recursive: Whether to list recursively
        
        Returns:
            List of workspace items (nested array format)
        """
        logger.debug(f"Listing paths: {paths} (file_types: {file_types}, recursive: {recursive})")
        
        # Build API parameters
        if file_types:
            api_params = {
                "recursive": True,
                "includeSubDirs": True,
                "excludeDirectories": False,
                "excludeObjects": False,
                "paths": paths,
                "query": {
                    "type": file_types
                }
            }
        else:
            api_params = {
                "recursive": recursive,
                "includeSubDirs": False,
                "paths": paths
            }
        
        result = self._call("Workspace.ls", api_params)
        
        logger.debug(f"Found {len(result) if isinstance(result, list) else 0} items")
        return result
    
    def get_metadata(self, path: str) -> Dict:
        """
        Get file/folder metadata.
        
        Args:
            path: Workspace path
        
        Returns:
            Metadata dictionary
        """
        logger.debug(f"Getting metadata for: {path}")
        
        result = self._call("Workspace.get", {
            "objects": [path],
            "metadata_only": True
        })
        
        logger.debug(f"Workspace.get result type: {type(result)}")
        logger.debug(f"Workspace.get result: {result}")
        
        # Parse nested result structure: [[metadata_array]]
        # The structure can be: [[[metadata_array]]] or [[metadata_array]]
        if isinstance(result, list):
            # Unwrap outer list
            if len(result) > 0:
                inner = result[0]
                
                # Check if inner is also a list
                if isinstance(inner, list):
                    if len(inner) > 0:
                        # Could be [[metadata_array]] or [[[metadata_array]]]
                        metadata_array = inner[0]
                        
                        # If metadata_array is also a list, unwrap again
                        if isinstance(metadata_array, list) and len(metadata_array) > 0:
                            # Check if this is the actual metadata or another wrapper
                            if isinstance(metadata_array[0], list):
                                metadata_array = metadata_array[0]
                        elif not isinstance(metadata_array, list):
                            # metadata_array is not a list, might be the actual data
                            logger.warning(f"Unexpected metadata_array type: {type(metadata_array)}")
                            raise Exception(f"Unexpected metadata structure. Got: {result}")
                        
                        # Now metadata_array should be the actual array
                        if not isinstance(metadata_array, list):
                            logger.error(f"metadata_array is not a list: {type(metadata_array)}, value: {metadata_array}")
                            raise Exception(f"Expected metadata array, got: {metadata_array}")
                        
                        if len(metadata_array) < 7:
                            logger.error(f"Metadata array too short: {len(metadata_array)} elements. Array: {metadata_array}")
                            raise Exception(f"Invalid metadata response: expected array with at least 7 elements, got {len(metadata_array)}")
                        
                        # Convert array to dictionary
                        user_meta = metadata_array[7] if len(metadata_array) > 7 else {}
                        auto_meta = metadata_array[8] if len(metadata_array) > 8 else {}
                        
                        # Extract app_id from metadata if this is a job_result
                        app_id = None
                        if isinstance(user_meta, dict) and "task_data" in user_meta:
                            task_data = user_meta.get("task_data", {})
                            if isinstance(task_data, dict):
                                app_id = task_data.get("app_id")
                        
                        # Also check autoMeta for app id
                        if not app_id and isinstance(auto_meta, dict):
                            if "app" in auto_meta:
                                app = auto_meta.get("app", {})
                                if isinstance(app, dict):
                                    app_id = app.get("id")
                        
                        metadata_dict = {
                            "name": metadata_array[0] if len(metadata_array) > 0 else "",
                            "type": metadata_array[1] if len(metadata_array) > 1 else "",
                            "path": metadata_array[2] if len(metadata_array) > 2 else "",
                            "creation_time": metadata_array[3] if len(metadata_array) > 3 else "",
                            "id": metadata_array[4] if len(metadata_array) > 4 else "",
                            "owner_id": metadata_array[5] if len(metadata_array) > 5 else "",
                            "size": metadata_array[6] if len(metadata_array) > 6 else 0,
                            "userMeta": user_meta,
                            "autoMeta": auto_meta,
                            "user_permissions": metadata_array[9] if len(metadata_array) > 9 else "",
                            "global_permission": metadata_array[10] if len(metadata_array) > 10 else "",
                            "link_reference": metadata_array[11] if len(metadata_array) > 11 else ""
                        }
                        
                        # Add app_id if found
                        if app_id:
                            metadata_dict["app_id"] = app_id
                            logger.debug(f"Extracted app_id from metadata: {app_id}")
                        
                        return metadata_dict
                    else:
                        logger.warning(f"Empty inner list: {inner}")
                else:
                    logger.warning(f"Inner result is not a list: {type(inner)}")
            else:
                logger.warning(f"Empty result list")
        else:
            logger.warning(f"Result is not a list: {type(result)}")
        
        # If we get here, the result structure was unexpected
        logger.error(f"Could not parse metadata. Full result: {result}")
        raise Exception(f"Could not parse metadata from workspace response. Result type: {type(result)}, Result: {result}")
    
    def download_file(self, path: str, local_path: str) -> str:
        """
        Download a file from workspace.
        
        Args:
            path: Workspace file path
            local_path: Local path to save file
        
        Returns:
            Local file path
        """
        logger.debug(f"Downloading: {path} -> {local_path}")
        
        # Get download URL
        result = self._call("Workspace.get_download_url", {
            "objects": [path]
        })
        
        # Extract download URL: result is [[url]]
        if isinstance(result, list) and len(result) > 0:
            if isinstance(result[0], list) and len(result[0]) > 0:
                download_url = result[0][0]
            else:
                download_url = result[0]
        else:
            raise Exception(f"Failed to get download URL for {path}")
        
        # Download the file
        headers = {"Authorization": self.token}
        response = requests.get(download_url, headers=headers, timeout=120)
        response.raise_for_status()
        
        # Write to local file
        with open(local_path, 'wb') as f:
            f.write(response.content)
        
        logger.debug(f"Downloaded {len(response.content)} bytes")
        return local_path
    
    def create_genome_group(self, genome_group_path: str, genome_ids: List[str]) -> Dict:
        """
        Create a genome group.
        
        Args:
            genome_group_path: Full workspace path for the group
            genome_ids: List of genome IDs
        
        Returns:
            Result dictionary
        """
        logger.info(f"Creating genome group: {genome_group_path} with {len(genome_ids)} genomes")
        
        group_name = genome_group_path.split('/')[-1]
        
        content = {
            'id_list': {
                'genome_id': genome_ids
            },
            'name': group_name
        }
        
        result = self._call("Workspace.create", {
            "objects": [[genome_group_path, 'genome_group', {}, content]]
        })
        
        logger.info("Genome group created successfully")
        return result
    
    def create_feature_group(self, feature_group_path: str, feature_ids: List[str]) -> Dict:
        """
        Create a feature group.
        
        Args:
            feature_group_path: Full workspace path for the group
            feature_ids: List of feature IDs
        
        Returns:
            Result dictionary
        """
        logger.info(f"Creating feature group: {feature_group_path} with {len(feature_ids)} features")
        
        group_name = feature_group_path.split('/')[-1]
        
        content = {
            'id_list': {
                'feature_id': feature_ids
            },
            'name': group_name
        }
        
        result = self._call("Workspace.create", {
            "objects": [[feature_group_path, 'feature_group', {}, content]]
        })
        
        logger.info("Feature group created successfully")
        return result
    
    def close(self):
        """Close the HTTP session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def extract_user_from_token(token: str) -> Optional[str]:
    """
    Extract user ID from BV-BRC authentication token.
    
    Token format: "un=username|..."
    
    Args:
        token: Authentication token
    
    Returns:
        User ID or None
    """
    if not token:
        return None
    
    try:
        user_id = token.split('|')[0].replace('un=', '')
        return user_id
    except Exception as e:
        logger.error(f"Failed to extract user from token: {e}")
        return None

