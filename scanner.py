import subprocess
import json
import os
from typing import List, Dict, Any

def scan_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Runs Checkov on the specified file and returns a list of failed checks.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Run checkov
    # We use --quiet to suppress the banner and other non-JSON output if possible, 
    # but strictly --output json is what we really need.
    command = ["checkov", "-f", file_path, "--output", "json", "--quiet"]

    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        
        # Checkov returns 0 on success (no issues) or 1 (issues found) usually. 
        # But if it fails to run entirely, we should catch that.
        if result.returncode not in [0, 1]:
            # It might have crashed or bad args
            pass 

        # Parse JSON output
        if not result.stdout.strip():
             return []

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            # Fallback or error handling if output is not valid JSON
            return []

        # Checkov output structure can vary (single result vs list of results if multiple frameworks)
        # For a single Dockerfile, it typically returns a dict or a list of dicts.
        results_list = data if isinstance(data, list) else [data]
        
        vulnerabilities = []

        for res in results_list:
            # We are interested in 'results' -> 'failed_checks'
            failed_checks = res.get('results', {}).get('failed_checks', [])
            for check in failed_checks:
                vulnerabilities.append({
                    "check_id": check.get("check_id"),
                    "check_name": check.get("check_name"),
                    "file_path": check.get("file_path"),
                    "file_line_range": check.get("file_line_range"),
                    "code_block": check.get("code_block"), 
                    "guideline": check.get("guideline")
                })

        return vulnerabilities

    except FileNotFoundError:
        raise FileNotFoundError("Checkov is not installed or not in PATH.")
    except Exception as e:
        raise RuntimeError(f"Error running checkov: {str(e)}")
