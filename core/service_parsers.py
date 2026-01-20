"""
Service-specific parsing coordinator.

This module handles Step 4 of the workflow: parsing downloaded files to extract
genome or feature IDs based on service type.
"""

import logging
from typing import Dict, List, Optional
from ..parsers import get_parser, get_registry

logger = logging.getLogger(__name__)


def parse_job_outputs(
    service_type: str,
    local_files: Dict[str, str],
    group_type: str
) -> List[str]:
    """
    Parse job output files to extract IDs.
    
    Routes to the appropriate service parser based on service_type.
    
    Args:
        service_type: Service type (API name like "GenomeAnnotation")
        local_files: Dictionary mapping workspace_path -> local_path
        group_type: "genome" or "feature"
    
    Returns:
        List of genome IDs or feature IDs
    """
    logger.info(f"Parsing {service_type} outputs for {group_type} IDs")
    logger.debug(f"Local files to parse: {len(local_files)}")
    
    # Get the parser for this service type
    parser = get_parser_for_service(service_type)
    
    if not parser:
        logger.warning(
            f"No parser registered for service type: {service_type}. "
            f"To add support, create a parser class and register it using:\n"
            f"  from bvbrc_groups_module.parsers import BaseParser, register_parser\n"
            f"  register_parser('{service_type}', YourParserClass)"
        )
        return []
    
    # Use the parser to extract IDs
    try:
        ids = parser.parse(local_files, group_type)
        logger.info(f"Parsed {len(ids)} ID(s) from {service_type} outputs")
        return ids
    except Exception as e:
        logger.error(f"Error parsing {service_type} outputs: {e}", exc_info=True)
        return []


def get_parser_for_service(service_type: str):
    """
    Get the appropriate parser for a service type.
    
    Args:
        service_type: Service type (API name)
    
    Returns:
        Parser instance or None if not registered
    """
    parser = get_parser(service_type)
    
    if parser:
        logger.debug(f"Found parser for {service_type}: {parser.__class__.__name__}")
    else:
        logger.debug(f"No parser registered for {service_type}")
        logger.debug(f"Registered parsers: {get_registry().list_registered()}")
    
    return parser

