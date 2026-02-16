import requests
import json
from typing import Dict, Any, Optional

OLLAMA_API_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "llama3"

def fix_vulnerability(vulnerability: Dict[str, Any], file_content: str, model: str = DEFAULT_MODEL) -> Dict[str, str]:
    """
    Uses Ollama to explain and fix the given vulnerability.
    Returns a dictionary with 'explanation' and 'fixed_code'.
    """
    
    check_id = vulnerability.get("check_id")
    check_name = vulnerability.get("check_name")
    code_block = vulnerability.get("code_block") # This might be a list of lines or a string depending on checkov output
    
    # Construct the prompt
    prompt = f"""
You are a DevSecOps expert. I have found a security vulnerability in my infrastructure code.
Vulnerability ID: {check_id}
Vulnerability Name: {check_name}

Here is the code context where the issue was found:
{code_block}

And here is the full file content for context:
{file_content}

Please do two things:
1. Explain why this is a security risk.
2. Provide a corrected version of the code that fixes this specific vulnerability.

Format your response as a JSON object with two keys: "explanation" and "fixed_code".
Ensure the "fixed_code" contains only the valid code block that replaces the vulnerable part, or the full corrected file if necessary.
"""

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json" # requesting JSON format from Ollama for easier parsing
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=300)
        response.raise_for_status()
        
        result = response.json()
        response_text = result.get("response", "")
        
        try:
            # Parse the JSON response from the LLM
            parsed_response = json.loads(response_text)
            explanation = parsed_response.get("explanation", "No explanation provided.")
            if not isinstance(explanation, str):
                explanation = str(explanation)

            fixed_code = parsed_response.get("fixed_code", "")
            
            # Handle case where LLM returns a list of strings (or lists) instead of a single string
            if isinstance(fixed_code, list):
                # Try to convert to string aggressively 
                cleaned_lines = []
                for item in fixed_code:
                    if isinstance(item, str):
                        cleaned_lines.append(item)
                    elif isinstance(item, list):
                        # Handle [[1, "line"], [2, "line"]] format seen in logs
                        # Join all parts of the inner list that are strings
                        inner_text = "".join([str(sub) for sub in item if isinstance(sub, str) or isinstance(sub, int)])
                        cleaned_lines.append(inner_text)
                    elif isinstance(item, dict):
                        # Maybe acts like {"code": "..."} or {"line": "..."}
                        cleaned_lines.append(item.get('code', item.get('content', str(item))))
                    else:
                        cleaned_lines.append(str(item))
                fixed_code = "\n".join(cleaned_lines)
            
            if not isinstance(fixed_code, str):
                fixed_code = str(fixed_code)

            return {
                "explanation": explanation,
                "fixed_code": fixed_code
            }
        except json.JSONDecodeError:
            # Fallback if LLM didn't return valid JSON despite instruction
            return {
                "explanation": response_text,
                "fixed_code": ""
            }

    except requests.exceptions.RequestException as e:
        return {
            "error": f"Failed to connect to Ollama: {str(e)}",
            "explanation": "Could not generate remediation due to LLM connection error.",
            "fixed_code": ""
        }
