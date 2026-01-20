"""
Template for creating new service-specific parsers.

Copy this file and implement the required methods for your service type.

Example usage:
    1. Copy this file to <service_name>_parser.py
    2. Rename the class to <ServiceName>Parser
    3. Implement the three required methods
    4. Register the parser in your application code
"""

import json
import logging
from typing import List, Dict
from pathlib import Path
from .base_parser import BaseParser

logger = logging.getLogger(__name__)


class TemplateParser(BaseParser):
    """
    Template parser for a service type.
    
    Replace this docstring with information about your service.
    """
    
    def extract_genome_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract genome IDs from service output files.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
                        These are the files downloaded from the workspace
        
        Returns:
            List of genome IDs
        
        Example:
            If your service produces a JSON file with genome IDs:
            
            genome_ids = []
            for workspace_path, local_path in local_files.items():
                if local_path.endswith('.json'):
                    with open(local_path, 'r') as f:
                        data = json.load(f)
                        if 'genome_id' in data:
                            genome_ids.append(data['genome_id'])
            return list(set(genome_ids))  # Remove duplicates
        """
        # TODO: Implement genome ID extraction for your service
        genome_ids = []
        
        for workspace_path, local_path in local_files.items():
            file_path = Path(local_path)
            
            try:
                # Example: Parse JSON files
                if file_path.suffix == '.json':
                    with open(local_path, 'r') as f:
                        data = json.load(f)
                        # Extract genome IDs from your data structure
                        # genome_ids.append(data['genome_id'])
                        pass
                
                # Example: Parse text files
                elif file_path.suffix == '.txt':
                    with open(local_path, 'r') as f:
                        for line in f:
                            # Extract genome IDs from lines
                            # genome_ids.append(line.strip())
                            pass
                
            except Exception as e:
                logger.error(f"Error parsing {file_path.name}: {e}", exc_info=True)
        
        # Remove duplicates and return
        return list(set(genome_ids))
    
    def extract_feature_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract feature IDs from service output files.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
        
        Returns:
            List of feature IDs
        
        Example:
            If your service produces a GFF file:
            
            feature_ids = []
            for workspace_path, local_path in local_files.items():
                if local_path.endswith('.gff'):
                    with open(local_path, 'r') as f:
                        for line in f:
                            if not line.startswith('#'):
                                fields = line.split('\t')
                                if len(fields) >= 9:
                                    attrs = fields[8]
                                    for attr in attrs.split(';'):
                                        if attr.startswith('ID='):
                                            feature_ids.append(attr.replace('ID=', ''))
            return list(set(feature_ids))
        """
        # TODO: Implement feature ID extraction for your service
        feature_ids = []
        
        for workspace_path, local_path in local_files.items():
            file_path = Path(local_path)
            
            try:
                # Example: Parse JSON files
                if file_path.suffix == '.json':
                    with open(local_path, 'r') as f:
                        data = json.load(f)
                        # Extract feature IDs from your data structure
                        # if 'features' in data:
                        #     for feature in data['features']:
                        #         feature_ids.append(feature['id'])
                        pass
                
            except Exception as e:
                logger.error(f"Error parsing {file_path.name}: {e}", exc_info=True)
        
        # Remove duplicates and return
        return list(set(feature_ids))
    
    def get_required_files(self, group_type: str) -> List[str]:
        """
        Return list of required file patterns for this service.
        
        Args:
            group_type: "genome" or "feature"
        
        Returns:
            List of file patterns (e.g., ["*.json", "*.gff"])
        
        Example:
            if group_type == "genome":
                return ["*.genome_object.json", "*.gbk"]
            else:
                return ["*.gff", "*.features.json"]
        """
        # TODO: Define which files are needed for genome vs feature groups
        if group_type == "genome":
            return ["*.json"]  # Replace with actual file patterns
        else:
            return ["*.json"]  # Replace with actual file patterns


# Example of how to register this parser:
#
# from bvbrc_groups_module.parsers import register_parser
# from bvbrc_groups_module.parsers.template_parser import TemplateParser
#
# # Register for your service type
# register_parser("MyServiceName", TemplateParser)

