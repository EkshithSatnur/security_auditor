# AI-Driven Infrastructure Security Auditor

This is a CLI tool I built using Python that helps developers find and fix security vulnerabilities in their Infrastructure-as-Code (IaC) files. It combines **Checkov** (a static analysis tool) with **Ollama** (a local AI) to not just flag issues, but also explain them and suggest code fixes.

## What It Does

-   **Scans** Dockerfiles and Kubernetes manifests for security flaws.
-   **Explains** *why* a particular configuration is dangerous (e.g., running as root).
-   **Suggests** a fixed version of the code using a local LLM (like Llama 3).

## Prerequisites

To run this on your machine, you'll need:

1.  **Python 3.10+**
2.  **Ollama** installed and running locally.
    -   Download it from [ollama.com](https://ollama.com).
    -   Make sure to pull a model first:
        ```bash
        ollama pull llama3
        ```

## Quick Start

1.  **Clone the repo and set up dependencies:**

    ```bash
    # Create a virtual environment (optional but recommended)
    python3 -m venv .venv
    source .venv/bin/activate
    
    # Install requirements
    pip install -r requirements.txt
    ```

2.  **Run the tool:**

    Point it at any Dockerfile or K8s YAML file you want to check. I've included a vulnerable sample to test with:

    ```bash
    python main.py --file vulnerable_samples/Dockerfile
    ```

    You can also specify a different AI model if you prefer (e.g., `mistral`):

    ```bash
    python main.py --file vulnerable_samples/Dockerfile --model mistral
    ```

## Project Structure

-   `main.py`: The entry point. Handles the CLI arguments and output.
-   `scanner.py`: Wraps checkov to run the scan and parse the JSON results.
-   `remediator.py`: Sends the vulnerability details to Ollama and processes the AI's response.
-   `vulnerable_samples/`: Contains a deliberately insecure Dockerfile for testing.

## Troubleshooting

-   **"Connection refused"**: Make sure Ollama is running (`ollama serve`).
-   **Output formatting issues**: The AI sometimes returns weirdly formatted JSON. The tool tries to handle it, but if it crashes, try running it again or switching models.
