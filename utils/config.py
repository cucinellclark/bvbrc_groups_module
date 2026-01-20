"""
Configuration for BV-BRC groups module.

Contains service mappings and output file definitions.
"""

from typing import Dict, List, Optional

# Service mapping from friendly names to API names
# Based on /home/ac.cucinell/bvbrc-dev/Copilot/BVBRC-MCP-Servers/bvbrc-mcp-server/config/service_mapping.json
SERVICE_MAPPING = {
    "friendly_to_api": {
        "date": "Date",
        "genome_assembly": "GenomeAssembly2",
        "genome_annotation": "GenomeAnnotation",
        "comprehensive_genome_analysis": "ComprehensiveGenomeAnalysis",
        "blast": "Homology",
        "primer_design": "PrimerDesign",
        "variation": "Variation",
        "tnseq": "TnSeq",
        "bacterial_genome_tree": "CodonTree",
        "gene_tree": "GeneTree",
        "core_genome_mlst": "CoreGenomeMLST",
        "whole_genome_snp": "WholeGenomeSNPAnalysis",
        "taxonomic_classification": "TaxonomicClassification",
        "metagenomic_binning": "MetagenomeBinning",
        "metagenomic_read_mapping": "MetagenomicReadMapping",
        "rnaseq": "RNASeq",
        "expression_import": "ExpressionImport",
        "sars_wastewater_analysis": "SARSWastewaterAnalysis",
        "sequence_submission": "SequenceSubmission",
        "influenza_ha_subtype_conversion": "InfluenzaHASubtypeConversion",
        "subspecies_classification": "SubspeciesClassification",
        "viral_assembly": "ViralAssembly",
        "genome_alignment": "GenomeAlignment",
        "sars_genome_analysis": "SARS2Assembly",
        "msa_snp_analysis": "MSA",
        "metacats": "MetaCATS",
        "proteome_comparison": "GenomeComparison",
        "comparative_systems": "ComparativeSystems",
        "docking": "Docking",
        "similar_genome_finder": "SimilarGenomeFinder",
        "fastqutils": "FastqUtils"
    }
}

# Reverse mapping
SERVICE_MAPPING["api_to_friendly"] = {
    v: k for k, v in SERVICE_MAPPING["friendly_to_api"].items()
}

# Service output file patterns
# Based on /home/ac.cucinell/bvbrc-dev/Copilot/BVBRC-MCP-Servers/bvbrc-mcp-server/config/service_outputs.json
SERVICE_OUTPUTS = {
    "GenomeAssembly2": {
        "contigs_fasta": "*.contigs.fasta",
        "assembly_report": "*.assembly_report.txt",
        "assembly_stats": "*.assembly_stats.json"
    },
    "GenomeAnnotation": {
        "genome_object": "*/genome.gto",
        "genbank_file": "*.gbk",
        "gff_file": "*.gff",
        "genome_report": "GenomeReport.html",
        "genome_file": "*.genome"
    },
    "ComprehensiveGenomeAnalysis": {
        "genome_object": "*/genome.gto",
        "contigs_fasta": "*.contigs.fasta",
        "annotation_report": "*.annotation_report.txt",
        "genbank_file": "*.gbk",
        "gff_file": "*.gff"
    },
    "Homology": {
        "blast_output": "*.blast_output.txt",
        "blast_json": "*.blast_output.json"
    },
    "RNASeq": {
        "expression_data": "*.expression_data.json",
        "differential_expression": "*.differential_expression.txt",
        "alignment_bam": "*.bam"
    },
    "TaxonomicClassification": {
        "classification_report": "*.classification_report.txt",
        "krona_html": "*.krona.html"
    },
    "Variation": {
        "vcf_file": "*.vcf",
        "variants_json": "*.variants.json"
    },
    "MetagenomeBinning": {
        "bins_directory": "*_bins",
        "binning_report": "*.binning_report.txt"
    },
    "MetagenomicReadMapping": {
        "mapping_report": "*.mapping_report.txt",
        "abundance_table": "*.abundance.tsv"
    },
    "CodonTree": {
        "tree_file": "*.nwk",
        "tree_svg": "*.svg"
    },
    "GeneTree": {
        "tree_file": "*.nwk",
        "alignment_file": "*.aln"
    },
    "WholeGenomeSNPAnalysis": {
        "snp_matrix": "*.snp_matrix.tsv",
        "tree_file": "*.nwk"
    },
    "ViralAssembly": {
        "contigs_fasta": "*.contigs.fasta",
        "assembly_report": "*.assembly_report.txt"
    },
    "SARS2Assembly": {
        "consensus_fasta": "*.consensus.fasta",
        "analysis_report": "*.analysis_report.txt"
    },
    "FastqUtils": {
        "processed_reads": "*_processed",
        "qc_report": "*.qc_report.txt"
    }
}

# Files needed for genome group creation (per service)
GENOME_GROUP_FILES = {
    "GenomeAnnotation": ["genome_file"],
    "ComprehensiveGenomeAnalysis": ["genome_object", "genbank_file"],
    "MetagenomeBinning": ["bins_directory"],
    "WholeGenomeSNPAnalysis": ["snp_matrix", "tree_file"],
    "CoreGenomeMLST": [],  # Will need metadata/parameters
    "ComparativeSystems": [],  # Will need metadata/parameters
    "CodonTree": ["tree_file"],
    "Homology": ["blast_json"],
    "TaxonomicClassification": ["classification_report"],
}

# Files needed for feature group creation (per service)
FEATURE_GROUP_FILES = {
    "GenomeAnnotation": ["gff_file", "genbank_file"],
    "ComprehensiveGenomeAnalysis": ["gff_file", "genbank_file"],
    "Homology": ["blast_json"],
    "RNASeq": ["expression_data", "differential_expression"],
    "GeneTree": ["alignment_file", "tree_file"],
    "Variation": ["vcf_file", "variants_json"],
}


def get_service_output_files(service_type: str) -> Dict[str, str]:
    """
    Get output file patterns for a service type.
    
    Args:
        service_type: Service type (API name like "GenomeAnnotation")
    
    Returns:
        Dictionary of output file patterns
    """
    return SERVICE_OUTPUTS.get(service_type, {})


def get_api_service_name(friendly_name: str) -> Optional[str]:
    """
    Convert friendly service name to API service name.
    
    Args:
        friendly_name: Friendly service name (e.g., "genome_annotation")
    
    Returns:
        API service name (e.g., "GenomeAnnotation") or None
    """
    return SERVICE_MAPPING["friendly_to_api"].get(friendly_name)


def get_friendly_service_name(api_name: str) -> Optional[str]:
    """
    Convert API service name to friendly service name.
    
    Args:
        api_name: API service name (e.g., "GenomeAnnotation")
    
    Returns:
        Friendly service name (e.g., "genome_annotation") or None
    """
    return SERVICE_MAPPING["api_to_friendly"].get(api_name)


def get_required_files_for_group(service_type: str, group_type: str) -> List[str]:
    """
    Get list of required file types for creating a group from a service.
    
    Args:
        service_type: Service type (API name)
        group_type: "genome" or "feature"
    
    Returns:
        List of required file type keys
    """
    if group_type == "genome":
        return GENOME_GROUP_FILES.get(service_type, [])
    else:
        return FEATURE_GROUP_FILES.get(service_type, [])

