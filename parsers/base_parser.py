"""
Base parser interface for service-specific parsers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class BaseParser(ABC):
    """Base parser interface for extracting IDs from service outputs."""
    
    def __init__(self):
        """Initialize the parser."""
        self.service_name = self.__class__.__name__.replace("Parser", "")
    
    @abstractmethod
    def extract_genome_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract genome IDs from service output files.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
        
        Returns:
            List of genome IDs
        """
        pass
    
    @abstractmethod
    def extract_feature_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract feature IDs from service output files.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
        
        Returns:
            List of feature IDs
        """
        pass
    
    @abstractmethod
    def get_required_files(self, group_type: str) -> List[str]:
        """
        Return list of required file patterns for this service.
        
        Args:
            group_type: "genome" or "feature"
        
        Returns:
            List of file patterns (e.g., ["*.gbk", "*.gff"])
        """
        pass
    
    def parse(self, local_files: Dict[str, str], group_type: str) -> List[str]:
        """
        Parse files and extract IDs based on group type.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
            group_type: "genome" or "feature"
        
        Returns:
            List of IDs (genome or feature)
        """
        logger.info(f"{self.service_name}: Parsing {len(local_files)} file(s) for {group_type} IDs")
        
        if group_type == "genome":
            ids = self.extract_genome_ids(local_files)
        elif group_type == "feature":
            ids = self.extract_feature_ids(local_files)
        else:
            logger.error(f"Invalid group type: {group_type}")
            return []
        
        logger.info(f"{self.service_name}: Extracted {len(ids)} {group_type} ID(s)")
        return ids

