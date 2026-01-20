"""
Setup file for bvbrc_groups_module.
"""

from setuptools import setup, find_packages

setup(
    name="bvbrc_groups_module",
    version="0.1.0",
    description="BV-BRC Groups Module - Create genome/feature groups from job results",
    author="BV-BRC Team",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.25.0",  # Required for BV-BRC Workspace API calls
        # Optional dependencies for advanced parsing:
        # "gffutils>=0.10",  # For advanced GFF file parsing
        # "biopython>=1.79",  # For advanced GenBank file parsing
    ],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)

