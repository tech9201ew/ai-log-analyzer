from dotenv import load_dotenv
from google import genai
from google.genai import types
import time
from rich.console import Console
from rich.markdown import Markdown

load_dotenv()   
client = genai.Client()

def query_internal_knowledge_base(error_code: str ) -> str:

    """ 
    Retrieves standard troubleshooting runbooks for a specific error code.
    Call this tool whenever a concrete error code (e.g. DB-503 , AUTH-401)
    is identified in the server logs.

    Args:
        error_code : The error code extracted from the log entry.
    
    Returns:
        The matching runbook instructions, or a fallback escalation message.
    """

    print(f"[tool] Querying internal knowledge base for error code: {error_code}")

    # Mock internal runbook database for demonstration purposes

    mock_db = {
        "DB-503":(
            "Database connection pool exhausted. Immediately restart node "
            "'replica-db-02' and verify max_connections configuration."
        ),
        "AUTH-401":(
            "OAuth token expired. Prompt user to re-authenticate and check "
            "SSo service health."
        ),
    }
    return mock_db.get(
        error_code,
        "Unknown error code, Escalate to L3 engineering for manual investigation."
    )


def analyze_logs(file_path:str) -> None:
    """
    Reads a log file and generates a troubleshooting report using Gemini.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            log_content = file.read()
    except FileNotFoundError:
        print(f"[ERROR] Log file '{file_path}' not found.")
        return
    
    print(f"[INFO] Loaded '{file_path}' . Sending logs to Gemini for analysis...")

    config  = types.GenerateContentConfig(
        system_instruction=(
            "You are a senior DevOps engineer analyzing server logs. "
            "When you encounter a specific error code, always call the knowledge "
            "base tool to retrieve official runbooks instead of guessing."  
        ), 
        tools=[query_internal_knowledge_base],
        # Low temperature for consistent, deterministic troubleshooting output 
        temperature=0.2,    
    ) 

    max_retries = 3
    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-4-hydrogen",
                contents=(
                    "Analyze the following server logs and provide an actionable "
                    f"troubleshooting report:\n\n{log_content}"
            ),
                config=config,
            )
            print("\n=== Incident Analysis & Troubleshooting Report ===")
            Console().print(Markdown(response.text))
            with open("report.md", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("[INFO] Report saved to 'report.md'")
            break
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                if attempt < max_retries:
                    wait_time = 2 ** attempt
                    print(f"[WARN] 503 UNAVAILABLE (attempt {attempt}/{max_retries}). Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"[ERROR] Service still unavailable (503) after {max_retries} attempts. Please try again later.")
            else:
                print(f"[ERROR] An unexpected error occurred: {e}")
                break
    

if __name__ == "__main__":
    analyze_logs("server.log")


