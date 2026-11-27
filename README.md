# Ai-log-analyzer

A lightweight Python CLI tool that reads server logs and generates structured troubleshooting reports using the Gemini API.

The main goal of this project is to practice grounding LLM outputs with function calling. Instead of letting the model guess generic fixes for infrastructure issues, it queries a local runbook lookup function whenever it detects specific internal error codes (e.g., DB-503, AUTH-401).

# How it works

1.Reads raw log entries from server.log.
2.Sends the logs to Gemini with a low temperature (0.2) and a DevOps system instruction.
3.If the model identifies a known error code, it triggers query_internal_knowledge_base(error_code) to fetch the exact internal remediation steps.
4.Handles transient API 503 UNAVAILABLE errors using exponential backoff (up to 3 retries).
5.Renders the final incident report in the terminal using rich and saves a Markdown copy to report.md.

# Files

analyzer.py — Main script containing the mock runbook database, Gemini API call, retry logic, and output rendering.

server.log — Sample server log file containing simulated incidents (DB timeout, JVM OOM, SSL expiration, rate limits, etc.).

report.md — Sample output generated from server.log.

requirements.txt — Python dependencies.

# Setup

Requires Python 3.9+ and a Gemini API key.

```
git clone https://github.com/<your-username>/ai-log-analyzer.git
cd ai-log-analyzer

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a .env file in the root directory and add your API key:
```
GEMINI_API_KEY=your_api_key_here
```

# Usage

Run the script against the included sample log:
```
python analyzer.py
```

# Example terminal output
```
[INFO] Loaded 'server.log' . Sending logs to Gemini for analysis...
[tool] Querying internal knowledge base for error code: DB-503

=== Incident Analysis & Troubleshooting Report ===
```
See report.md for the full generated output.

# Current Limitations

Mock knowledge base: query_internal_knowledge_base currently reads from a hardcoded Python dictionary.
Hardcoded input path: server.log is currently hardcoded in analyzer.py.


[View full generated report](./report.md)

![Demo Output](demo1.png)
![Demo Output](demo2.png)
![Demo Output](demo3.png)