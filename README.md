# RainbowCrack Lab Automation

This is a safe automation helper for authorized lab use ONLY. It automates rainbow table generation and hash cracking for educational purposes.

## ⚠️ IMPORTANT SAFETY NOTICE

- **LAB USE ONLY** - Do NOT run this script against production systems
- Requires explicit written authorization before use
- All activities are logged and monitored
- Evidence is collected and secured

## Prerequisites

1. **RainbowCrack Tools** - Download from https://project-rainbowcrack.com/
   - `rtgen.exe` - Rainbow table generator
   - `rtsort.exe` - Rainbow table sorter  
   - `rcrack.exe` - Rainbow cracker

2. **Python 3.8+** with standard libraries

3. **GPG** (optional) - For encrypting sensitive outputs

## Directory Structure

```
RainbowCrack Lab/
├── rainbowcrack_automation_lab.py  # Main automation script
├── AUTHORIZATION.txt               # Required authorization file
├── README.md                      # This file
├── hash_inputs/                   # Place hash files here
│   └── sample_hashes.txt         # Sample hashes for testing
├── tables/                        # Rainbow tables will be stored here
├── outputs/                       # All outputs go here
│   ├── evidence/                 # Evidence files
│   └── automation.log            # Activity log
```

## Usage Examples

### 1. Generate Rainbow Tables

```bash
# Generate MD5 rainbow table for lowercase letters, length 1-7
python rainbowcrack_automation_lab.py --mode generate_tables --table-name md5-loweralpha-1-7

# Generate with custom parameters
python rainbowcrack_automation_lab.py --mode generate_tables --table-name md5-numeric-1-4 --algo md5 --charset numeric --minlen 1 --maxlen 4 --chain-len 1000 --chain-count 1000
```

### 2. Crack Hashes

```bash
# Crack hashes using generated tables
python rainbowcrack_automation_lab.py --mode crack --hashfile sample_hashes.txt

# Use specific table
python rainbowcrack_automation_lab.py --mode crack --hashfile sample_hashes.txt --table-name md5-loweralpha-1-7
```

### 3. Complete Workflow

```bash
# Generate tables and crack hashes in one command
python rainbowcrack_automation_lab.py --mode all --table-name md5-loweralpha-1-7 --hashfile sample_hashes.txt
```

### 4. Dry Run (Test Without Executing)

```bash
# Test the commands without actually running them
python rainbowcrack_automation_lab.py --mode generate_tables --table-name test-table --dry-run
```

## Command Line Options

- `--mode`: Operation mode (`generate_tables`, `crack`, `all`)
- `--table-name`: Name for generated tables (required for generation)
- `--algo`: Hash algorithm (`md5`, `ntlm`, etc.) - default: `md5`
- `--charset`: Character set (`loweralpha`, `numeric`, `mixalpha`, etc.) - default: `loweralpha`
- `--minlen`: Minimum password length - default: `1`
- `--maxlen`: Maximum password length - default: `7`
- `--chain-len`: Rainbow chain length - default: `9000`
- `--chain-count`: Number of chains - default: `9000`
- `--hashfile`: Hash file name (relative to `hash_inputs/`)
- `--dry-run`: Test mode (no actual execution)
- `--verbose`: Detailed logging

## Output Files

### Evidence Files (in `outputs/evidence/`)
- `rcrack_output_*.log` - Raw rcrack output
- `findings_redacted_*.csv` - Redacted findings (safe to share)
- `plaintext_mappings_*.gpg` - Encrypted plaintext mappings (if GPG configured)

### Reports (in `outputs/`)
- `short_report_summary.json` - Summary statistics
- `evidence_bundle_*.zip` - Complete evidence package
- `automation.log` - Detailed activity log

## Security Features

1. **Authorization Required** - Must have valid `AUTHORIZATION.txt`
2. **Lab Directory Enforcement** - Only runs in designated lab directory
3. **Hash File Validation** - Validates input hash files
4. **Evidence Redaction** - Sensitive data is redacted in reports
5. **Encrypted Storage** - Plaintext mappings are encrypted (if GPG available)
6. **Comprehensive Logging** - All activities are logged

## Troubleshooting

### Common Issues

1. **"Authorization file not found"**
   - Ensure `AUTHORIZATION.txt` exists in the lab directory
   - Check file permissions

2. **"Tools not found on PATH"**
   - Install RainbowCrack tools
   - Add tools to system PATH
   - Or place tools in the lab directory

3. **"Hash file validation failed"**
   - Check hash file format (one hash per line)
   - Ensure file is in `hash_inputs/` directory
   - Remove comments and empty lines

4. **"No table directories found"**
   - Generate rainbow tables first using `--mode generate_tables`
   - Check `tables/` directory for generated tables

### Getting Help

- Check `outputs/automation.log` for detailed error messages
- Use `--verbose` flag for more detailed output
- Use `--dry-run` to test commands without execution

## Legal Notice

This tool is for educational and authorized lab use only. Users are responsible for ensuring they have proper authorization before using this tool. The authors are not responsible for any misuse of this software.
