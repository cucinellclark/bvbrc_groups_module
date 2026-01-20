# BV-BRC Groups Module

## Overview

The BV-BRC Groups Module enables automatic creation of genome or feature groups from job results stored in the BV-BRC workspace. Given a workspace path to a jobs folder, the module will discover job results, analyze their outputs, and create groups containing the relevant genome or feature IDs.

## Quick Start

### Basic Usage

```python
from bvbrc_groups_module import create_groups_from_job_results

# Create a genome group from all job results in a workspace path
result = create_groups_from_job_results(
    workspace_path="/user/home/WorkspaceOutputFolder/MyProject",
    group_type="genome",
    group_name="MyGenomeGroup",
    token="your_auth_token"
)

# Create a feature group from a specific service type
result = create_groups_from_job_results(
    workspace_path="/user/home/WorkspaceOutputFolder/MyProject",
    group_type="feature",
    group_name="MyFeatureGroup",
    service_type="GenomeAnnotation",  # Only process annotation jobs
    token="your_auth_token"
)
```

### Adding a Custom Parser

To add support for a new service type, create a parser and register it:

```python
from bvbrc_groups_module.parsers import BaseParser, register_parser

class MyServiceParser(BaseParser):
    def extract_genome_ids(self, local_files):
        # Your implementation here
        return []
    
    def extract_feature_ids(self, local_files):
        # Your implementation here
        return []
    
    def get_required_files(self, group_type):
        return ["*.json"]

# Register the parser
register_parser("MyServiceName", MyServiceParser)

# Now the module will automatically use this parser for MyServiceName jobs
```

See [PARSER_HOWTO.md](./PARSER_HOWTO.md) for detailed instructions.

## Architecture

The module is organized into five main steps:

1. **Workspace Query** (`core/workspace_query.py`) - Query workspace to discover job results
2. **File Metadata** (`core/file_metadata.py`) - Retrieve metadata for workspace files
3. **File Downloader** (`core/file_downloader.py`) - Download files for local analysis
4. **Service Parsers** (`parsers/`) - Parse service-specific outputs to extract IDs
5. **Group Creator** (`core/group_creator.py`) - Create genome/feature groups in workspace

## Implementation Plan

See [PLAN.md](./PLAN.md) for detailed implementation plan.

## Service-Specific Parsing

See [SERVICE_PARSING_GUIDE.md](./SERVICE_PARSING_GUIDE.md) for detailed information about how each service's outputs are parsed.

## Key Features

- **Automatic Service Detection**: Identifies service types from job result directories
- **Service-Specific Parsing**: Each service has a dedicated parser for extracting IDs
- **Flexible Group Creation**: Supports both genome and feature groups
- **Error Handling**: Gracefully handles missing files, parsing errors, and invalid IDs
- **Direct API Integration**: Uses BV-BRC Workspace API directly (no MCP server needed)
- **Comprehensive Logging**: Detailed logging at each step for debugging and monitoring

## Supported Services

### Genome Group Services
- GenomeAnnotation
- ComprehensiveGenomeAnalysis
- MetagenomeBinning
- WholeGenomeSNPAnalysis
- CoreGenomeMLST
- ComparativeSystems
- BacterialGenomeTree

### Feature Group Services
- GenomeAnnotation (features)
- BLAST (Homology)
- RNASeq
- GeneTree
- Variation

### Services Requiring Special Handling
- GenomeAssembly2 (needs downstream annotation)
- ViralAssembly (needs downstream annotation)
- TaxonomicClassification
- MetagenomicReadMapping

## Module Structure

```
bvbrc_groups_module/
├── __init__.py                 # Main API
├── README.md                   # This file
├── PLAN.md                     # Detailed implementation plan
├── PARSER_HOWTO.md             # How to add custom parsers
├── SERVICE_PARSING_GUIDE.md   # Service-specific parsing details
├── core/                       # Core functionality
│   ├── workspace_query.py     # Step 1: Query workspace
│   ├── file_metadata.py       # Step 2: Get file metadata
│   ├── file_downloader.py     # Step 3: Download files
│   ├── service_parsers.py     # Step 4: Route to parsers
│   └── group_creator.py        # Step 5: Create groups
├── parsers/                    # Parser system
│   ├── base_parser.py         # Base parser interface
│   ├── parser_registry.py     # Parser registration system
│   └── parser_template.py      # Template for creating parsers
└── utils/                      # Utilities
    ├── workspace_api.py        # Direct Workspace API client
    ├── workspace_client.py     # Simplified workspace client wrapper
    └── config.py               # Configuration
```

## Dependencies

- `requests` - For HTTP requests to BV-BRC Workspace API
- Python standard library: `json`, `os`, `pathlib`, `typing`, `abc`, `logging`
- Optional: `gffutils` (for advanced GFF parsing), `BioPython` (for advanced GenBank parsing)

## Implementation Status

**Status**: Core Implementation Complete

- [x] Architecture design
- [x] Service analysis
- [x] Step 1: Workspace query implementation
- [x] Step 2: File metadata implementation
- [x] Step 3: File downloader implementation
- [x] Step 4: Parser infrastructure (registry system)
- [x] Step 5: Group creator implementation
- [x] Integration and main entry point
- [x] Parser template and documentation
- [ ] Service-specific parsers (add as needed using template)
- [ ] Testing with real workspace data

## Installation

From the WorkflowEngineDev directory:

```bash
# Install the module
pip install -e bvbrc_groups_module

# Or just install dependencies
pip install -r bvbrc_groups_module/requirements.txt
```

## Next Steps

1. **Test workspace querying**: Verify it discovers jobs correctly
2. **Test file metadata**: Ensure it identifies relevant files
3. **Test downloads**: Verify file downloading works
4. **Create first parser**: Implement a parser for one service (e.g., GenomeAnnotation)
5. **Test group creation**: End-to-end test with real data

The module is ready to use - just add service-specific parsers as needed using the template!

## Notes

- Each service type has different output file structures
- Some services don't directly produce genome/feature IDs (e.g., assembly)
- Workspace paths may have nested directory structures
- Genome IDs and feature IDs have specific formats that must be validated

## Contact

For questions or issues, refer to the implementation plan or service parsing guide.

