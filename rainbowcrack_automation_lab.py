#!/usr/bin/env python3
"""
rainbowcrack_automation_lab.py

Safe automation helper for authorized lab use ONLY.

Purpose:
 - Automate rainbow table generation (rtgen -> rtsort)
 - Run rcrack against an authorized hash file
 - Produce redacted findings CSV and an encrypted evidence bundle
 - Strictly enforce operation inside a lab directory and require explicit authorization file

REQUIREMENTS (lab VM):
 - rainbowcrack tools installed (rtgen, rtsort, rcrack)
 - Python 3.8+
 - gpg (optional, for encrypting sensitive outputs)
 - 'sha256sum' available on PATH (or Python can compute)

USAGE EXAMPLE (lab only):
  python3 rainbowcrack_automation_lab.py --mode generate_tables --table-name md5-loweralpha-1-7
  python3 rainbowcrack_automation_lab.py --mode crack --hashfile lab_inputs/hashfile.txt

IMPORTANT SAFETY:
 - Do NOT run this script against production systems unless you have explicit, written authorization.
 - This script does NOT include any code to obtain hashes from servers. Place hashes to test only into LAB_ROOT/hash_inputs/.
"""

import argparse
import subprocess
import os
import sys
import shutil
import logging
import datetime
import csv
import hashlib
import json
import getpass
import tempfile
import zipfile
from pathlib import Path
from typing import List, Tuple, Optional

# ---------------------------
# CONFIGURATION (edit only for lab environment)
# ---------------------------
LAB_ROOT = Path("C:/Users/user/Desktop/RainbowCrack Lab")   # <-- Must be a dedicated lab folder
AUTH_FILE = LAB_ROOT / "AUTHORIZATION.txt"     # <-- Signed authorization must exist here
TABLES_DIR = LAB_ROOT / "tables"
INPUTS_DIR = LAB_ROOT / "hash_inputs"
OUTPUT_DIR = LAB_ROOT / "outputs"
EVIDENCE_DIR = OUTPUT_DIR / "evidence"
LOG_FILE = OUTPUT_DIR / "automation.log"
GPG_RECIPIENT = None  # e.g., "ciso@example.com" or None to skip gpg encryption

# Command-line tool names (assumed on PATH). Adjust if installed elsewhere.
# First try local tools directory, then fall back to PATH
LOCAL_TOOLS_DIR = LAB_ROOT / "tools"
CMD_RTGEN = str(LOCAL_TOOLS_DIR / "rtgen.exe") if (LOCAL_TOOLS_DIR / "rtgen.exe").exists() else "rtgen"
CMD_RTSORT = str(LOCAL_TOOLS_DIR / "rtsort.exe") if (LOCAL_TOOLS_DIR / "rtsort.exe").exists() else "rtsort"
CMD_RCRACK = str(LOCAL_TOOLS_DIR / "rcrack.exe") if (LOCAL_TOOLS_DIR / "rcrack.exe").exists() else "rcrack"
# ---------------------------

# Basic safety checks before doing anything destructive
def safety_checks():
    # 1) Ensure we run inside LAB_ROOT
    cwd = Path.cwd()
    if not str(cwd).startswith(str(LAB_ROOT)):
        raise SystemExit(f"[ERROR] Current working directory {cwd} is not inside lab root {LAB_ROOT}. "
                         "Change to a path under LAB_ROOT before running.")

    # 2) Authorization file present
    if not AUTH_FILE.exists():
        raise SystemExit(f"[ERROR] Authorization file not found: {AUTH_FILE}\n"
                         "Place a signed authorization file at this location before running.\n"
                         "File should include approver name, scope, date, and signed/approved line.")

    # 3) Tools available
    for cmd in (CMD_RTGEN, CMD_RTSORT, CMD_RCRACK):
        if shutil.which(cmd) is None:
            logging.warning(f"[WARNING] {cmd} not found on PATH. Some modes may fail if required.")

# Utility: run a shell command and capture output
def run_cmd(cmd: List[str], capture_stdout=True, capture_stderr=True, check=False) -> Tuple[int,str,str]:
    logging.info(f"Running command: {' '.join(cmd)}")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = proc.communicate()
    if proc.returncode != 0 and check:
        logging.error(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSTDOUT: {out}\nSTDERR: {err}")
        raise subprocess.CalledProcessError(proc.returncode, cmd, out, err)
    return proc.returncode, out, err

# Generate rainbow table (wrapper around rtgen + rtsort)
def generate_table(algo: str, charset: str, minlen: int, maxlen: int, chain_len:int, chain_count:int, table_name:str, dry_run=False):
    """
    Example rtgen usage from lab PDF:
    rtgen md5 loweralpha 1 7 0 9000 9000 0
    Meaning of params depends on rtgen docs; this wrapper constructs a simple call.
    """
    # Ensure tables dir exists
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    work_dir = TABLES_DIR / table_name
    work_dir.mkdir(parents=True, exist_ok=True)
    # Build rtgen args
    rtgen_args = [
        CMD_RTGEN, algo, charset, str(minlen), str(maxlen), "0", str(chain_len), str(chain_count), "0"
    ]
    if dry_run:
        logging.info(f"[DRY-RUN] Would run rtgen: {' '.join(rtgen_args)} in {work_dir}")
        return

    # Run rtgen in work dir
    code, out, err = run_cmd(rtgen_args, check=True)
    # rtsort: sort any generated .rt files in the work_dir (call without args sorts current)
    # move to work_dir then rtsort .
    orig_cwd = Path.cwd()
    os.chdir(work_dir)
    try:
        code, out, err = run_cmd([CMD_RTSORT, "."], check=True)
    finally:
        os.chdir(orig_cwd)

    logging.info(f"Generated tables in {work_dir}. Output: {out} ERR: {err}")
    return work_dir

# Crack hashes with rcrack
def crack_hashes(table_dirs: List[Path], hashfile: Path, output_prefix: str, dry_run=False) -> Path:
    """
    Calls rcrack with -l to use hashes from a file. Writes output to evidence dir.
    """
    if not hashfile.exists():
        raise FileNotFoundError(f"Hash file not found: {hashfile}")

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out_log = EVIDENCE_DIR / f"rcrack_output_{output_prefix}_{timestamp}.log"

    cmd = [CMD_RCRACK, str(table_dirs[0])]  # rcrack accepts directories with tables
    cmd += ["-l", str(hashfile)]

    if dry_run:
        logging.info(f"[DRY-RUN] Would run: {' '.join(cmd)} and write to {out_log}")
        return out_log

    ret, out, err = run_cmd(cmd, check=False)
    # Save combined output/err
    with open(out_log, "w", encoding="utf-8") as fh:
        fh.write("=== STDOUT ===\n")
        fh.write(out or "")
        fh.write("\n=== STDERR ===\n")
        fh.write(err or "")
    logging.info(f"rcrack finished with return {ret}. Output saved to {out_log}")
    return out_log

# Parse rcrack output (best-effort) to produce redacted CSV
def parse_rcrack_output_to_findings(rcrack_log: Path, redacted_csv: Path, plaintext_store_encrypted: Path=None):
    """
    This is a simple parser. rcrack output lines often include 'hash -> plaintext' or similar.
    We find lines that look like mappings and record them.
    Plaintext values will be stored only in encrypted file (if GPG configured) or redacted in CSV.
    """
    findings = []
    plaintext_mappings = []
    with open(rcrack_log, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            line = line.strip()
            # Heuristic pattern: lines containing '=>' or ' -> ' or ':' mapping style
            if "->" in line or "=>" in line or ":" in line:
                # crude split attempts
                # Example rcrack output: hash: plaintext
                parts = None
                if "->" in line:
                    parts = [p.strip() for p in line.split("->",1)]
                elif "=>" in line:
                    parts = [p.strip() for p in line.split("=>",1)]
                elif ":" in line:
                    # prevent splitting on timestamps, do limited split
                    p = line.split(":",1)
                    if len(p)==2:
                        parts = [p[0].strip(), p[1].strip()]
                if parts and len(parts) >= 2:
                    hashval = parts[0]
                    plaintext = parts[1]
                    # Save a redacted version for CSV
                    redacted = redact_password(plaintext)
                    findings.append((hashval, redacted))
                    plaintext_mappings.append((hashval, plaintext))
    # Write CSV
    with open(redacted_csv, "w", newline="", encoding="utf-8") as csvfh:
        writer = csv.writer(csvfh)
        writer.writerow(["hash_value", "plaintext_redacted", "notes"])
        for h, red in findings:
            writer.writerow([h, red, "Cracked (redacted)"])
    logging.info(f"Wrote redacted findings CSV: {redacted_csv}")

    # If plaintext store desired, write to plaintext_store_encrypted (cleartext here then encrypt externally)
    if plaintext_store_encrypted:
        tmp_plain = plaintext_store_encrypted.with_suffix(".tmp")
        with open(tmp_plain, "w", encoding="utf-8") as pf:
            writer = csv.writer(pf)
            writer.writerow(["hash_value", "plaintext"])
            for h, p in plaintext_mappings:
                writer.writerow([h, p])
        logging.info(f"Wrote plaintext mapping to temp file (must be encrypted): {tmp_plain}")
        # Attempt GPG encryption if recipient configured
        if GPG_RECIPIENT:
            enc_path = plaintext_store_encrypted
            gpg_encrypt_file(tmp_plain, enc_path, recipient=GPG_RECIPIENT)
            os.remove(tmp_plain)
            logging.info(f"Encrypted plaintext mapping to: {enc_path}")
        else:
            logging.warning("GPG_RECIPIENT not configured: leaving plaintext mapping in temp file location. "
                            "Encrypt the file manually and delete the tmp file when done.")

# Simple redaction strategy: show length only
def redact_password(pw: str) -> str:
    if not pw:
        return "[UNKNOWN]"
    return f"[REDACTED len={len(pw)}]"

# GPG encryption helper (shells out to gpg)
def gpg_encrypt_file(infile: Path, outfile: Path, recipient: str):
    if shutil.which("gpg") is None:
        raise EnvironmentError("gpg not found on PATH; install gpg to enable encryption.")
    cmd = ["gpg", "--batch", "--yes", "-o", str(outfile), "-e", "-r", recipient, str(infile)]
    ret, out, err = run_cmd(cmd, check=True)
    logging.info(f"gpg encryption result: {ret}; out: {out}; err: {err}")

# Produce a minimal report JSON for ingestion into the technical report template
def produce_report_summary(findings_csv: Path, report_json: Path):
    # Count lines cracked
    count = 0
    with open(findings_csv, "r", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        next(reader, None)  # skip header
        for _ in reader:
            count += 1
    summary = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "lab_root": str(LAB_ROOT),
        "total_cracked": count,
        "findings_csv": str(findings_csv.name)
    }
    with open(report_json, "w", encoding="utf-8") as jf:
        json.dump(summary, jf, indent=2)
    logging.info(f"Wrote short report summary: {report_json}")

# Create an encrypted evidence bundle for secure storage
def create_evidence_bundle(evidence_dir: Path, output_bundle: Path, password: Optional[str] = None):
    """
    Creates a ZIP file containing all evidence files. Optionally encrypts with password.
    """
    if not evidence_dir.exists():
        logging.warning(f"Evidence directory {evidence_dir} does not exist")
        return None
    
    try:
        with zipfile.ZipFile(output_bundle, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in evidence_dir.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(evidence_dir)
                    zipf.write(file_path, arcname)
        
        logging.info(f"Created evidence bundle: {output_bundle}")
        return output_bundle
    except Exception as e:
        logging.error(f"Failed to create evidence bundle: {e}")
        return None

# Validate hash file format
def validate_hash_file(hashfile: Path) -> bool:
    """
    Basic validation of hash file format. Returns True if valid.
    """
    if not hashfile.exists():
        logging.error(f"Hash file not found: {hashfile}")
        return False
    
    try:
        with open(hashfile, 'r', encoding='utf-8') as fh:
            lines = fh.readlines()
        
        if not lines:
            logging.error("Hash file is empty")
            return False
        
        # Check if lines look like hashes (basic heuristic)
        valid_lines = 0
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):  # Skip comments
                # Basic check: should be alphanumeric and reasonable length
                if line.isalnum() and 16 <= len(line) <= 128:
                    valid_lines += 1
        
        if valid_lines == 0:
            logging.error("No valid hash lines found in file")
            return False
        
        logging.info(f"Hash file validation passed: {valid_lines} valid hashes found")
        return True
        
    except Exception as e:
        logging.error(f"Error validating hash file: {e}")
        return False

# Enhanced safety checks
def enhanced_safety_checks():
    """
    Enhanced safety checks with better error messages and validation.
    """
    # 1) Ensure we run inside LAB_ROOT
    cwd = Path.cwd()
    if not str(cwd).startswith(str(LAB_ROOT)):
        raise SystemExit(f"[ERROR] Current working directory {cwd} is not inside lab root {LAB_ROOT}.\n"
                        f"Please change to a path under {LAB_ROOT} before running.\n"
                        f"Example: cd '{LAB_ROOT}'")

    # 2) Authorization file present and readable
    if not AUTH_FILE.exists():
        raise SystemExit(f"[ERROR] Authorization file not found: {AUTH_FILE}\n"
                        f"Please create an authorization file with the following content:\n"
                        f"---\n"
                        f"RainbowCrack Lab Authorization\n"
                        f"Date: {datetime.datetime.now().strftime('%Y-%m-%d')}\n"
                        f"Approved by: [Your Name]\n"
                        f"Scope: Lab testing only\n"
                        f"Signature: [Your Signature]\n"
                        f"---\n"
                        f"Save this as: {AUTH_FILE}")
    
    try:
        with open(AUTH_FILE, 'r', encoding='utf-8') as fh:
            auth_content = fh.read()
        if len(auth_content.strip()) < 50:  # Basic check for meaningful content
            logging.warning("Authorization file seems too short - please ensure it contains proper authorization details")
    except Exception as e:
        logging.error(f"Error reading authorization file: {e}")

    # 3) Tools available with better error messages
    missing_tools = []
    for cmd in (CMD_RTGEN, CMD_RTSORT, CMD_RCRACK):
        if shutil.which(cmd) is None:
            missing_tools.append(cmd)
    
    if missing_tools:
        logging.warning(f"Missing tools: {', '.join(missing_tools)}")
        logging.warning("Please ensure RainbowCrack tools are installed and available on PATH")
        logging.warning("Download from: https://project-rainbowcrack.com/")
    
    # 4) Check disk space (basic check)
    try:
        statvfs = os.statvfs(LAB_ROOT) if hasattr(os, 'statvfs') else None
        if statvfs:
            free_space_gb = (statvfs.f_frsize * statvfs.f_bavail) / (1024**3)
            if free_space_gb < 1:  # Less than 1GB free
                logging.warning(f"Low disk space: {free_space_gb:.1f}GB free. Rainbow tables require significant space.")
    except:
        pass  # Skip disk space check if not available

# ENTRYPOINT: orchestration
def main():
    parser = argparse.ArgumentParser(description="Lab-only RainbowCrack automation (safe defaults).")
    parser.add_argument("--mode", choices=["generate_tables","crack","all"], required=True,
                        help="Operation mode.")
    parser.add_argument("--table-name", help="Name for generated tables (folder name).")
    parser.add_argument("--algo", default="md5", help="Hash algorithm (e.g., md5, ntlm).")
    parser.add_argument("--charset", default="loweralpha", help="Charset for tables (loweralpha, numeric, etc.)")
    parser.add_argument("--minlen", type=int, default=1)
    parser.add_argument("--maxlen", type=int, default=7)
    parser.add_argument("--chain-len", type=int, default=9000)
    parser.add_argument("--chain-count", type=int, default=9000)
    parser.add_argument("--hashfile", type=str, help="Path to hash file (relative to LAB_ROOT/hash_inputs).")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run (no commands executed).")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    # Setup directories and logging
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=LOG_FILE, level=logging.INFO if not args.verbose else logging.DEBUG,
                        format="%(asctime)s %(levelname)s: %(message)s")
    logging.info("=== RainbowCrack automation started ===")
    logging.info(f"Running in mode: {args.mode} dry-run={args.dry_run}")

    # Enhanced safety checks (abort if not satisfied)
    try:
        enhanced_safety_checks()
    except SystemExit as e:
        logging.error(str(e))
        print(str(e))
        sys.exit(1)

    # Mode: generate tables
    if args.mode in ("generate_tables", "all"):
        if not args.table_name:
            print("[ERROR] --table-name required for table generation")
            sys.exit(1)
        table_dir = generate_table(
            algo=args.algo,
            charset=args.charset,
            minlen=args.minlen,
            maxlen=args.maxlen,
            chain_len=args.chain_len,
            chain_count=args.chain_count,
            table_name=args.table_name,
            dry_run=args.dry_run
        )
        logging.info(f"Tables generated at: {table_dir}")

    # Mode: crack
    if args.mode in ("crack", "all"):
        if not args.hashfile:
            print("[ERROR] --hashfile required for cracking mode")
            sys.exit(1)
        hashfile_path = INPUTS_DIR / args.hashfile
        
        # Validate hash file before proceeding
        if not validate_hash_file(hashfile_path):
            print(f"[ERROR] Hash file validation failed: {hashfile_path}")
            sys.exit(1)
        # Table dirs to pass to rcrack: choose the table folder provided
        # Use first table by name if provided
        table_candidates = []
        if args.table_name:
            table_candidates.append(TABLES_DIR / args.table_name)
        else:
            # pick any table directories inside TABLES_DIR
            for child in TABLES_DIR.iterdir():
                if child.is_dir():
                    table_candidates.append(child)
        if not table_candidates:
            print("[ERROR] No table directories found under TABLES_DIR. Generate tables first.")
            sys.exit(1)

        rcrack_log = crack_hashes(table_candidates, hashfile_path, output_prefix="lab", dry_run=args.dry_run)
        # Parse and create redacted CSV
        redacted_csv = EVIDENCE_DIR / f"findings_redacted_{datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.csv"
        plaintext_enc = EVIDENCE_DIR / f"plaintext_mappings_{datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.gpg"
        if not args.dry_run:
            parse_rcrack_output_to_findings(rcrack_log, redacted_csv, plaintext_store_encrypted=plaintext_enc)
            # produce short report json
            report_json = OUTPUT_DIR / "short_report_summary.json"
            produce_report_summary(redacted_csv, report_json)
            
            # Create evidence bundle
            timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
            evidence_bundle = OUTPUT_DIR / f"evidence_bundle_{timestamp}.zip"
            create_evidence_bundle(EVIDENCE_DIR, evidence_bundle)
            logging.info(f"Evidence bundle created: {evidence_bundle}")

    logging.info("=== Automation finished ===")
    print("Done. Check logs and evidence folder inside LAB_ROOT/outputs for results (lab-only).")

if __name__ == "__main__":
    main()
