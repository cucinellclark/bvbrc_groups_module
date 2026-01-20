# BV-BRC Groups Module

## Overview

The BV-BRC Groups Module enables automatic creation of genome or feature groups from job results stored in the BV-BRC workspace. Given a list of job result paths, the module will process each job result, extract IDs from their outputs, and create a single group containing all the aggregated IDs.

## Quick Start

### Basic Usage

```python
from bvbrc_groups_module import create_groups_from_job_results

# Create a genome group from a single job result
result = create_groups_from_job_results(
    job_result_paths="/user/home/WorkspaceOutputFolder/MyProject/job1",
    group_type="genome",
    group_name="MyGenomeGroup",
    token="your_auth_token"
)

# Create a genome group from multiple job results (all IDs aggregated into one group)
result = create_groups_from_job_results(
    job_result_paths=[
        "/user/home/WorkspaceOutputFolder/MyProject/job1",
        "/user/home/WorkspaceOutputFolder/MyProject/job2",
        "/user/home/WorkspaceOutputFolder/MyProject/job3"
    ],
    group_type="genome",
    group_name="MyGenomeGroup",
    token="your_auth_token"
)

# Filter by service type (only process specific service types)
result = create_groups_from_job_results(
    job_result_paths=[
        "/user/home/WorkspaceOutputFolder/MyProject/job1",
        "/user/home/WorkspaceOutputFolder/MyProject/job2"
    ],
    group_type="genome",
    group_name="MyGenomeGroup",
    service_type="GenomeAnnotation",  # Only process annotation jobs
    token="your_auth_token"
)
```

**Important Notes:**
- All paths must be job result paths (not directories)
- All job results must have an `app_id` field
- If any path is invalid or missing an `app_id`, the function will terminate gracefully with a clear error message listing the problematic paths
- If a parser is not available for a detected service type, the function will terminate gracefully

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

- **Multiple Job Result Processing**: Process multiple job results and aggregate all IDs into one group
- **Automatic Service Detection**: Identifies service types from job result metadata (app_id)
- **Service-Specific Parsing**: Each service has a dedicated parser for extracting IDs
- **Flexible Group Creation**: Supports both genome and feature groups
- **Input Validation**: Validates all paths are job results and have app_ids before processing
- **Graceful Error Handling**: Terminates gracefully with clear error messages for invalid inputs or missing parsers
- **Direct API Integration**: Uses BV-BRC Workspace API directly (no MCP server needed)
- **Comprehensive Logging**: Detailed logging at each step for debugging and monitoring

## Supported Services

### Implemented Parsers
- **GenomeAnnotation**: Extracts genome IDs from `*.genome` JSON files

### Planned Services (Parsers Needed)

#### Genome Group Services
- ComprehensiveGenomeAnalysis
- MetagenomeBinning
- WholeGenomeSNPAnalysis
- CoreGenomeMLST
- ComparativeSystems
- BacterialGenomeTree

#### Feature Group Services
- GenomeAnnotation (features)
- BLAST (Homology)
- RNASeq
- GeneTree
- Variation

**Note**: To add support for a new service, create a parser following the template in `PARSER_HOWTO.md` and register it using `register_parser()`.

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

**Status**: Core Implementation Complete, GenomeAnnotation Parser Implemented

- [x] Architecture design
- [x] Service analysis
- [x] Step 1: Workspace query implementation
- [x] Step 2: File metadata implementation
- [x] Step 3: File downloader implementation
- [x] Step 4: Parser infrastructure (registry system)
- [x] Step 5: Group creator implementation
- [x] Integration and main entry point
- [x] Parser template and documentation
- [x] Multiple job result path support
- [x] Input validation (job result paths and app_ids)
- [x] GenomeAnnotation parser (extracts IDs from *.genome files)
- [ ] Additional service-specific parsers (add as needed using template)
- [x] Testing with real workspace data

## Installation

From the WorkflowEngineDev directory:

```bash
# Install the module
pip install -e bvbrc_groups_module

# Or just install dependencies
pip install -r bvbrc_groups_module/requirements.txt
```

## Example: GenomeAnnotation Parser

The GenomeAnnotation parser demonstrates how parsers work:

1. **Downloads** the `*.genome` file from the job result's hidden directory
2. **Loads** it as JSON
3. **Extracts** the `"id"` field from the JSON
4. **Deletes** the temporary file after processing
5. **Returns** the genome ID for group creation

```python
from bvbrc_groups_module.parsers import register_parser
from bvbrc_groups_module.parsers.genome_annotation_parser import GenomeAnnotationParser

# Register the parser
register_parser("GenomeAnnotation", GenomeAnnotationParser)

# Now use it
result = create_groups_from_job_results(
    job_result_paths=["/path/to/genome_annotation_job"],
    group_type="genome",
    group_name="MyGroup",
    token="your_token"
)
```

## Next Steps

1. **Add more parsers**: Implement parsers for other services using the template
2. **Test with multiple job results**: Verify aggregation works correctly
3. **Extend GenomeAnnotation parser**: Add feature ID extraction for feature groups

The module is ready to use - just add service-specific parsers as needed using the template!

## Notes

- Each service type has different output file structures
- Some services don't directly produce genome/feature IDs (e.g., assembly)
- Workspace paths may have nested directory structures
- Genome IDs and feature IDs have specific formats that must be validated

## Contact

For questions or issues, refer to the implementation plan or service parsing guide.

