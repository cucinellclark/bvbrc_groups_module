"""
Service-specific parsers for extracting genome and feature IDs.

This module provides a base parser class and registry system for easily
adding new service-specific parsers.
"""

from .base_parser import BaseParser
from .parser_registry import ParserRegistry, register_parser, get_parser, get_registry

__all__ = [
    "BaseParser",
    "ParserRegistry",
    "register_parser",
    "get_parser",
    "get_registry",
]
