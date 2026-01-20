"""
Parser registry for managing service-specific parsers.

This module provides a registry system that makes it easy to add new parsers
for different service types.
"""

import logging
from typing import Dict, Optional, Type
from .base_parser import BaseParser

logger = logging.getLogger(__name__)


class ParserRegistry:
    """
    Registry for service-specific parsers.
    
    Allows easy registration and retrieval of parsers for different service types.
    """
    
    def __init__(self):
        """Initialize the parser registry."""
        self._parsers: Dict[str, Type[BaseParser]] = {}
    
    def register(self, service_type: str, parser_class: Type[BaseParser]) -> None:
        """
        Register a parser for a service type.
        
        Args:
            service_type: Service type (API name like "GenomeAnnotation")
            parser_class: Parser class (must inherit from BaseParser)
        
        Raises:
            ValueError: If parser_class doesn't inherit from BaseParser
        """
        if not issubclass(parser_class, BaseParser):
            raise ValueError(
                f"Parser class {parser_class.__name__} must inherit from BaseParser"
            )
        
        self._parsers[service_type] = parser_class
        logger.info(f"Registered parser for service type: {service_type}")
    
    def get(self, service_type: str) -> Optional[BaseParser]:
        """
        Get a parser instance for a service type.
        
        Args:
            service_type: Service type (API name)
        
        Returns:
            Parser instance or None if not found
        """
        parser_class = self._parsers.get(service_type)
        if parser_class:
            return parser_class()
        return None
    
    def is_registered(self, service_type: str) -> bool:
        """
        Check if a parser is registered for a service type.
        
        Args:
            service_type: Service type (API name)
        
        Returns:
            True if parser is registered
        """
        return service_type in self._parsers
    
    def list_registered(self) -> list:
        """
        Get list of all registered service types.
        
        Returns:
            List of service type names
        """
        return list(self._parsers.keys())


# Global parser registry instance
_global_registry = ParserRegistry()


def register_parser(service_type: str, parser_class: Type[BaseParser]) -> None:
    """
    Register a parser in the global registry.
    
    Convenience function for registering parsers.
    
    Args:
        service_type: Service type (API name like "GenomeAnnotation")
        parser_class: Parser class (must inherit from BaseParser)
    
    Example:
        >>> from bvbrc_groups_module.parsers import BaseParser, register_parser
        >>> 
        >>> class MyServiceParser(BaseParser):
        >>>     def extract_genome_ids(self, local_files):
        >>>         # Implementation here
        >>>         return []
        >>>     
        >>>     def extract_feature_ids(self, local_files):
        >>>         # Implementation here
        >>>         return []
        >>>     
        >>>     def get_required_files(self, group_type):
        >>>         return ["*.output.json"]
        >>> 
        >>> register_parser("MyService", MyServiceParser)
    """
    _global_registry.register(service_type, parser_class)


def get_parser(service_type: str) -> Optional[BaseParser]:
    """
    Get a parser instance from the global registry.
    
    Args:
        service_type: Service type (API name)
    
    Returns:
        Parser instance or None if not found
    """
    return _global_registry.get(service_type)


def get_registry() -> ParserRegistry:
    """
    Get the global parser registry instance.
    
    Returns:
        Global ParserRegistry instance
    """
    return _global_registry

