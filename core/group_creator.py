"""
Group creator for creating genome and feature groups.

This module handles Step 5 of the workflow: creating genome or feature groups
in the workspace using extracted IDs.
"""

import logging
import re
from typing import Dict, List, Tuple, Optional
from ..utils.workspace_client import WorkspaceClient

logger = logging.getLogger(__name__)


def create_genome_group(
    genome_ids: List[str],
    group_name: str,
    group_path: Optional[str] = None,
    token: str = None
) -> Dict:
    """
    Create a genome group in the workspace.
    
    Args:
        genome_ids: List of genome IDs
        group_name: Name for the group
        group_path: Optional full path for group (default: /{user}/home/Genome Groups/{group_name})
        token: Authentication token
    
    Returns:
        Dictionary with creation result:
        {
            "success": bool,
            "group_name": str,
            "group_path": str,
            "ids_count": int,
            "ids": List[str],
            "error": str (if failed)
        }
    """
    logger.info(f"Creating genome group: {group_name}")
    logger.info(f"Genome IDs: {len(genome_ids)}")
    
    # Validate genome IDs
    valid_ids, invalid_ids = validate_genome_ids(genome_ids)
    
    if invalid_ids:
        logger.warning(f"Found {len(invalid_ids)} invalid genome IDs")
        for inv_id in invalid_ids[:10]:
            logger.warning(f"  Invalid: {inv_id}")
    
    if not valid_ids:
        error_msg = "No valid genome IDs to create group"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0
        }
    
    # Determine group path
    if not group_path:
        # Extract user from token
        user_id = _extract_user_from_token(token)
        if user_id:
            group_path = f"/{user_id}/home/Genome Groups/{group_name}"
        else:
            error_msg = "Could not determine user ID for group path"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "group_name": group_name,
                "ids_count": len(valid_ids)
            }
    
    logger.info(f"Group path: {group_path}")
    logger.info(f"Valid genome IDs: {len(valid_ids)}")
    
    # Create the group
    client = WorkspaceClient(token=token)
    
    result = client.create_genome_group(
        genome_ids=valid_ids,
        group_path=group_path
    )
    
    # Add additional information
    result.update({
        "group_name": group_name,
        "ids": valid_ids,
        "invalid_ids": invalid_ids
    })
    
    if result.get("success"):
        logger.info(f"Successfully created genome group at {group_path}")
    else:
        logger.error(f"Failed to create genome group: {result.get('error')}")
    
    return result


def create_feature_group(
    feature_ids: List[str],
    group_name: str,
    group_path: Optional[str] = None,
    token: str = None
) -> Dict:
    """
    Create a feature group in the workspace.
    
    Args:
        feature_ids: List of feature IDs
        group_name: Name for the group
        group_path: Optional full path for group (default: /{user}/home/Feature Groups/{group_name})
        token: Authentication token
    
    Returns:
        Dictionary with creation result:
        {
            "success": bool,
            "group_name": str,
            "group_path": str,
            "ids_count": int,
            "ids": List[str],
            "error": str (if failed)
        }
    """
    logger.info(f"Creating feature group: {group_name}")
    logger.info(f"Feature IDs: {len(feature_ids)}")
    
    # Validate feature IDs
    valid_ids, invalid_ids = validate_feature_ids(feature_ids)
    
    if invalid_ids:
        logger.warning(f"Found {len(invalid_ids)} invalid feature IDs")
        for inv_id in invalid_ids[:10]:
            logger.warning(f"  Invalid: {inv_id}")
    
    if not valid_ids:
        error_msg = "No valid feature IDs to create group"
        logger.error(error_msg)
        return {
            "success": False,
            "error": error_msg,
            "group_name": group_name,
            "ids_count": 0
        }
    
    # Determine group path
    if not group_path:
        # Extract user from token
        user_id = _extract_user_from_token(token)
        if user_id:
            group_path = f"/{user_id}/home/Feature Groups/{group_name}"
        else:
            error_msg = "Could not determine user ID for group path"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "group_name": group_name,
                "ids_count": len(valid_ids)
            }
    
    logger.info(f"Group path: {group_path}")
    logger.info(f"Valid feature IDs: {len(valid_ids)}")
    
    # Create the group
    client = WorkspaceClient(token=token)
    
    result = client.create_feature_group(
        feature_ids=valid_ids,
        group_path=group_path
    )
    
    # Add additional information
    result.update({
        "group_name": group_name,
        "ids": valid_ids,
        "invalid_ids": invalid_ids
    })
    
    if result.get("success"):
        logger.info(f"Successfully created feature group at {group_path}")
    else:
        logger.error(f"Failed to create feature group: {result.get('error')}")
    
    return result


def validate_genome_ids(genome_ids: List[str]) -> Tuple[List[str], List[str]]:
    """
    Validate genome IDs.
    
    Genome IDs typically are numeric or have specific patterns.
    
    Args:
        genome_ids: List of genome IDs to validate
    
    Returns:
        Tuple of (valid_ids, invalid_ids)
    """
    logger.debug(f"Validating {len(genome_ids)} genome IDs")
    
    valid_ids = []
    invalid_ids = []
    
    # Genome ID patterns
    # Examples: "123.456", "123456", "83332.12"
    genome_id_pattern = re.compile(r'^\d+(\.\d+)?$')
    
    for genome_id in genome_ids:
        genome_id = str(genome_id).strip()
        
        if not genome_id:
            invalid_ids.append(genome_id)
            continue
        
        # Check against pattern
        if genome_id_pattern.match(genome_id):
            valid_ids.append(genome_id)
        else:
            # Also accept genome IDs with "genome." prefix
            if genome_id.startswith("genome."):
                genome_id_clean = genome_id.replace("genome.", "")
                if genome_id_pattern.match(genome_id_clean):
                    valid_ids.append(genome_id)
                else:
                    invalid_ids.append(genome_id)
            else:
                invalid_ids.append(genome_id)
    
    logger.debug(f"Valid: {len(valid_ids)}, Invalid: {len(invalid_ids)}")
    return valid_ids, invalid_ids


def validate_feature_ids(feature_ids: List[str]) -> Tuple[List[str], List[str]]:
    """
    Validate feature IDs.
    
    Feature IDs must have a specific format with dots.
    Examples: "fig|123456.3.peg.1234", "123456.3.peg.1234"
    
    Must have dot before last 3 characters for proper formatting.
    
    Args:
        feature_ids: List of feature IDs to validate
    
    Returns:
        Tuple of (valid_ids, invalid_ids)
    """
    logger.debug(f"Validating {len(feature_ids)} feature IDs")
    
    valid_ids = []
    invalid_ids = []
    
    # Feature ID pattern
    # Must contain at least one dot and have proper structure
    # Examples: "fig|123456.3.peg.1234", "123456.3.peg.1234"
    feature_id_pattern = re.compile(r'.+\.\d+\.(peg|rna|CDS)\.[\w\-]+', re.IGNORECASE)
    
    for feature_id in feature_ids:
        feature_id = str(feature_id).strip()
        
        if not feature_id:
            invalid_ids.append(feature_id)
            continue
        
        # Check for dot in correct position (4th from end: "X.peg.123" has dot before "peg")
        if len(feature_id) >= 4 and '.' in feature_id:
            # Check against pattern
            if feature_id_pattern.match(feature_id):
                valid_ids.append(feature_id)
            else:
                # Try to fix common issues
                # If missing dot before last 3 chars, try to add it
                if len(feature_id) >= 4 and feature_id[-4] != '.':
                    fixed_id = feature_id[:-3] + '.' + feature_id[-3:]
                    if feature_id_pattern.match(fixed_id):
                        logger.debug(f"Auto-fixed feature ID: {feature_id} -> {fixed_id}")
                        valid_ids.append(fixed_id)
                    else:
                        invalid_ids.append(feature_id)
                else:
                    invalid_ids.append(feature_id)
        else:
            invalid_ids.append(feature_id)
    
    logger.debug(f"Valid: {len(valid_ids)}, Invalid: {len(invalid_ids)}")
    return valid_ids, invalid_ids


def _extract_user_from_token(token: str) -> Optional[str]:
    """
    Extract user ID from authentication token.
    
    Token format: "un=username|..."
    
    Args:
        token: Authentication token
    
    Returns:
        User ID or None
    """
    if not token:
        return None
    
    try:
        # Token format: "un=username|..."
        user_id = token.split('|')[0].replace('un=', '')
        return user_id
    except Exception as e:
        logger.error(f"Failed to extract user from token: {e}")
        return None

