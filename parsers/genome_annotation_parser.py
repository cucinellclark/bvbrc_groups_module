"""
GenomeAnnotation service parser.

This parser handles GenomeAnnotation job results and extracts genome/feature IDs
from the output files.
"""

import json
import logging
from typing import List, Dict
from pathlib import Path
from .base_parser import BaseParser

logger = logging.getLogger(__name__)


class GenomeAnnotationParser(BaseParser):
    """
    Parser for GenomeAnnotation service outputs.
    
    For now, this parser is set up to download GenomeReport.html.
    In the future, it can be extended to extract genome/feature IDs from the files.
    """
    
    def extract_genome_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract genome IDs from GenomeAnnotation output files.
        
        Loads the *.genome file as JSON and extracts the "id" field.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
        
        Returns:
            List of genome IDs
        """
        logger.info("Extracting genome IDs from GenomeAnnotation outputs")
        genome_ids = []
        
        # Process each *.genome file
        for workspace_path, local_path in local_files.items():
            file_path = Path(local_path)
            if not file_path.exists():
                logger.warning(f"File not found: {local_path}")
                continue
            
            try:
                logger.info(f"Loading *.genome file: {file_path.name}")
                
                # Load the file as JSON
                with open(local_path, 'r', encoding='utf-8') as f:
                    genome_data = json.load(f)
                
                # Extract the "id" field
                if isinstance(genome_data, dict):
                    genome_id = genome_data.get("id")
                    if genome_id:
                        genome_ids.append(str(genome_id))
                        logger.info(f"Extracted genome ID: {genome_id}")
                    else:
                        logger.warning(f"No 'id' field found in *.genome file: {file_path.name}")
                else:
                    logger.warning(f"*.genome file is not a JSON object: {file_path.name}")
                
                # Delete the file after processing
                file_path.unlink()
                logger.debug(f"Deleted temporary file: {local_path}")
                
            except json.JSONDecodeError as e:
                logger.error(f"Error parsing JSON from *.genome file {file_path.name}: {e}", exc_info=True)
            except Exception as e:
                logger.error(f"Error processing *.genome file {file_path.name}: {e}", exc_info=True)
        
        return genome_ids
    
    def extract_feature_ids(self, local_files: Dict[str, str]) -> List[str]:
        """
        Extract feature IDs from GenomeAnnotation output files.
        
        Args:
            local_files: Dictionary mapping workspace_path -> local_path
        
        Returns:
            List of feature IDs
        """
        logger.info("Extracting feature IDs from GenomeAnnotation outputs")
        feature_ids = []
        
        # TODO: Implement feature ID extraction from GenomeReport.html or other files
        # For now, just verify files were downloaded
        for workspace_path, local_path in local_files.items():
            file_path = Path(local_path)
            if file_path.exists():
                logger.debug(f"Found file: {file_path.name}")
            else:
                logger.warning(f"File not found: {local_path}")
        
        return feature_ids
    
    def get_required_files(self, group_type: str) -> List[str]:
        """
        Return list of required file patterns for GenomeAnnotation.
        
        Args:
            group_type: "genome" or "feature"
        
        Returns:
            List of file patterns
        """
        # Require *.genome file
        return ["*.genome"]

