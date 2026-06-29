# Multi-Source Candidate Data Transformer

This project implements a configurable data pipeline that ingests candidate data from multiple sources (both structured and unstructured), normalizes the data, deduplicates and merges it into a single canonical profile, and applies a runtime configuration to project the output into a specific schema.

## Features
- **Extractors**: Supports Recruiter CSV, unstructured Recruiter Notes (TXT), and semi-structured ATS JSON blobs.
- **Normalizers**: Built-in normalization for E.164 phone numbers and canonical skills.
- **Merger**: Confidence-weighted conflict resolution. Keeps track of provenance for every field.
- **Projector**: Runtime projection layer allowing you to subset fields, rename keys, and specify behaviors for missing data.

## Getting Started

### Prerequisites
- Python 3.10+

### Setup
1. Clone this repository.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install pydantic pytest
   ```

## Running the Pipeline

A command-line interface (`cli.py`) is provided. It reads all files from an input directory and a JSON configuration file, then outputs the merged and projected profiles.

```bash
python cli.py --inputs mock_inputs --config config.json --output output.json
```

## Running Tests

Tests are written using `pytest`.

```bash
python -m pytest tests/
```

## Design Document
Please see `design.md` for a one-page technical breakdown of the pipeline design, schema, and edge cases.
