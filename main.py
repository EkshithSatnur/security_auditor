import argparse
import sys
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown
from scanner import scan_file
from remediator import fix_vulnerability

console = Console()

def main():
    parser = argparse.ArgumentParser(description="AI-Driven Infrastructure Security Auditor")
    parser.add_argument("--file", "-f", required=True, help="Path to the IaC file (Dockerfile or Kubernetes YAML)")
    parser.add_argument("--model", "-m", default="llama3", help="Ollama model to use (default: llama3)")
    
    args = parser.parse_args()
    
    file_path = args.file
    model = args.model
    
    if not os.path.exists(file_path):
        console.print(f"[bold red]Error:[/bold red] File not found: {file_path}")
        sys.exit(1)

    with open(file_path, "r") as f:
        file_content = f.read()

    console.print(Panel(f"[bold blue]Scanning file:[/bold blue] {file_path}", title="Security Scan"))

    try:
        vulnerabilities = scan_file(file_path)
    except Exception as e:
        console.print(f"[bold red]Error running scanner:[/bold red] {e}")
        sys.exit(1)

    if not vulnerabilities:
        console.print("[bold green]No vulnerabilities found![/bold green]")
        return

    console.print(f"[bold red]Found {len(vulnerabilities)} vulnerabilities.[/bold red]")

    for idx, vuln in enumerate(vulnerabilities, 1):
        check_id = vuln.get('check_id')
        check_name = vuln.get('check_name')
        
        console.print(f"\n[bold yellow]--- Vulnerability {idx}/{len(vulnerabilities)} ---[/bold yellow]")
        console.print(f"[bold]ID:[/bold] {check_id}")
        console.print(f"[bold]Name:[/bold] {check_name}")
        
        # Ask AI for help
        with console.status(f"[bold green]Consulting AI ({model})...[/bold green]", spinner="dots"):
            remediation = fix_vulnerability(vuln, file_content, model)
        
        if "error" in remediation:
             console.print(f"[bold red]AI Error:[/bold red] {remediation['error']}")
        else:
            explanation = remediation.get("explanation", "")
            fixed_code = remediation.get("fixed_code", "")
            
            console.print(Panel(Markdown(explanation), title="AI Explanation", border_style="cyan"))
            
            if fixed_code:
                syntax = Syntax(fixed_code, "dockerfile" if "Dockerfile" in file_path else "yaml", theme="monokai", line_numbers=True)
                console.print(Panel(syntax, title="AI Suggested Fix", border_style="green"))

if __name__ == "__main__":
    main()
