#!/usr/bin/env python3
"""
AI Failure Analyzer Script
==========================
This is the brain of the AI CI Failure Analysis pipeline.

It takes CI failure logs and source code as input, sends them to
Google Gemini (via Vertex AI), and outputs a structured analysis
including root cause, failure summary, recommended fix, and
confidence score.

Usage:
    python scripts/ai_analyzer.py \
        --logs-file ci_failure_logs.txt \
        --source-dir src/ \
        --test-dir tests/ \
        --output-file ai_analysis_result.json

Required Environment Variables:
    GCP_PROJECT_ID  - Google Cloud Project ID
    GCP_REGION      - Google Cloud Region (default: us-central1)
    FAILED_JOBS     - Comma-separated list of failed job names
"""

import argparse
import json
import os
import sys
import glob
import traceback

# ─────────────────────────────────────────────────────────────
# Vertex AI / Gemini Setup
# ─────────────────────────────────────────────────────────────

try:
    import vertexai
    from vertexai.generative_models import GenerativeModel, Part
except ImportError:
    print("ERROR: google-cloud-aiplatform is not installed.")
    print("Run: pip install google-cloud-aiplatform")
    sys.exit(1)


# ─────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────

# Maximum number of log lines to send to the AI
# (to stay within token limits)
MAX_LOG_LINES = 300

# Gemini model to use
GEMINI_MODEL = "gemini-2.5-flash"

# Confidence threshold for auto-fixing
CONFIDENCE_THRESHOLD = 80


# ─────────────────────────────────────────────────────────────
# Helper Functions
# ─────────────────────────────────────────────────────────────

def read_file_safe(filepath: str) -> str:
    """Read a file safely, returning empty string on error."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception as e:
        print(f"Warning: Could not read {filepath}: {e}")
        return ""


def collect_source_files(directory: str, extensions: tuple = (".py",)) -> dict:
    """
    Collect all source files from a directory into a dict.

    Returns:
        dict mapping relative file paths to their contents.
    """
    files = {}
    if not os.path.isdir(directory):
        print(f"Warning: Directory {directory} does not exist.")
        return files

    for ext in extensions:
        for filepath in glob.glob(
            os.path.join(directory, "**", f"*{ext}"), recursive=True
        ):
            rel_path = os.path.relpath(filepath)
            content = read_file_safe(filepath)
            if content.strip():  # Skip empty files
                files[rel_path] = content

    return files


def truncate_logs(logs: str, max_lines: int = MAX_LOG_LINES) -> str:
    """
    Truncate logs to the last N lines.
    CI failure details are typically at the end of the log.
    """
    lines = logs.split("\n")
    if len(lines) <= max_lines:
        return logs

    truncated = lines[-max_lines:]
    header = f"[... {len(lines) - max_lines} earlier lines truncated ...]\n"
    return header + "\n".join(truncated)


def build_prompt(logs: str, source_files: dict, test_files: dict,
                 failed_jobs: str) -> str:
    """
    Build the analysis prompt for Gemini.

    This prompt instructs the AI to analyze the CI failure and
    return a structured JSON response.
    """

    # Format source files
    source_section = ""
    for path, content in source_files.items():
        source_section += f"\n--- File: {path} ---\n{content}\n"

    # Format test files
    test_section = ""
    for path, content in test_files.items():
        test_section += f"\n--- File: {path} ---\n{content}\n"

    prompt = f"""You are an expert CI/CD failure analyst and Python developer.

A CI pipeline has failed. Your job is to:
1. Analyze the failure logs
2. Identify the root cause
3. Provide a clear summary
4. Suggest a specific code fix
5. Rate your confidence in the fix

FAILED JOBS: {failed_jobs}

== CI FAILURE LOGS ==
{logs}

== SOURCE CODE ==
{source_section}

== TEST CODE ==
{test_section}

IMPORTANT INSTRUCTIONS:
- Carefully read the error messages and tracebacks in the logs.
- Compare the error with the source code to identify the bug.
- If the failure is a test failure, determine whether the bug is in the SOURCE
  code or the TEST code, and fix the appropriate one.
- If the failure is a linting error, fix the style issue in the affected file.
- Provide the COMPLETE fixed file content (not just the changed lines).

Respond ONLY with valid JSON in this exact format (no markdown, no backticks):
{{
    "root_cause": "A clear, concise description of what caused the failure",
    "failure_summary": "A brief summary of what failed and why",
    "failed_jobs": "{failed_jobs}",
    "recommended_fix": {{
        "file": "relative/path/to/file.py",
        "original_code": "the specific line(s) that need to change",
        "fixed_code": "THE COMPLETE CORRECTED FILE CONTENT (entire file, not just the fix)",
        "description": "what the fix changes and why"
    }},
    "confidence": 85,
    "explanation": "Detailed explanation of the analysis and why this fix should work"
}}

CONFIDENCE SCORING GUIDE:
- 90-100: Obvious bug with clear fix (e.g., typo, wrong operator, missing import)
- 70-89: Likely root cause identified, fix is reasonable but might need adjustment
- 50-69: Root cause partially identified, fix is a best guess
- Below 50: Unclear failure, fix is speculative

If you cannot determine a fix, set "recommended_fix" to null and confidence below 50.
"""
    return prompt


def parse_ai_response(response_text: str) -> dict:
    """
    Parse the AI response, handling potential JSON formatting issues.
    Uses multiple strategies to extract valid JSON from the response.
    """
    import re

    cleaned = response_text.strip()

    last_error = None

    # Strategy 1: Try to extract JSON from ```json ... ``` code blocks
    # Use regex to find content between code block markers
    code_block_match = re.search(
        r'```(?:json)?\s*\n(.*?)\n\s*```',
        cleaned,
        re.DOTALL
    )
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1).strip())
        except json.JSONDecodeError as e:
            last_error = e

    # Strategy 2: Try parsing the raw text as JSON directly
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        last_error = e

    # Strategy 3: Find the first '{' and last '}' and try parsing that
    first_brace = cleaned.find('{')
    last_brace = cleaned.rfind('}')
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        try:
            return json.loads(cleaned[first_brace:last_brace + 1])
        except json.JSONDecodeError as e:
            last_error = e

    # All strategies failed — return fallback
    print(f"Warning: Failed to parse AI response as JSON")
    if last_error:
        print(f"JSONDecodeError: {last_error.msg} at line {last_error.lineno} col {last_error.colno}")
    print(f"Raw response:\n{response_text[:500]}")

    return {
        "root_cause": f"AI response could not be parsed: {str(last_error) if last_error else 'Unknown Error'}",
        "failure_summary": f"The AI returned a non-JSON response. Raw: {response_text[:200]}",
        "failed_jobs": os.environ.get("FAILED_JOBS", "Unknown"),
        "recommended_fix": None,
        "confidence": 0,
        "explanation": "The AI response could not be parsed as JSON. Manual investigation required."
    }



# ─────────────────────────────────────────────────────────────
# Main Analysis Function
# ─────────────────────────────────────────────────────────────

def analyze_failure(
    logs_file: str,
    source_dir: str,
    test_dir: str,
    output_file: str,
) -> dict:
    """
    Main function that orchestrates the AI failure analysis.

    Args:
        logs_file: Path to the CI failure logs file.
        source_dir: Path to the source code directory.
        test_dir: Path to the test code directory.
        output_file: Path to write the analysis result JSON.

    Returns:
        dict with the analysis result.
    """

    # ── 1. Read inputs ───────────────────────────────────────
    print("📖 Reading CI failure logs...")
    raw_logs = read_file_safe(logs_file)
    if not raw_logs.strip():
        print("ERROR: No log content found!")
        result = {
            "root_cause": "No CI logs available",
            "failure_summary": "The CI failure logs could not be downloaded or were empty.",
            "failed_jobs": os.environ.get("FAILED_JOBS", "Unknown"),
            "recommended_fix": None,
            "confidence": 0,
            "explanation": "Without logs, no analysis is possible."
        }
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        return result

    logs = truncate_logs(raw_logs)
    print(f"   Log size: {len(raw_logs)} chars → truncated to {len(logs)} chars")

    print("📁 Collecting source files...")
    source_files = collect_source_files(source_dir)
    print(f"   Found {len(source_files)} source file(s): {list(source_files.keys())}")

    print("📁 Collecting test files...")
    test_files = collect_source_files(test_dir)
    print(f"   Found {len(test_files)} test file(s): {list(test_files.keys())}")

    failed_jobs = os.environ.get("FAILED_JOBS", "Unknown")
    print(f"❌ Failed jobs: {failed_jobs}")

    # ── 2. Initialize Vertex AI ──────────────────────────────
    project_id = os.environ.get("GCP_PROJECT_ID")
    region = os.environ.get("GCP_REGION", "us-central1")

    if not project_id:
        print("ERROR: GCP_PROJECT_ID environment variable is not set!")
        sys.exit(1)

    print(f"🔑 Initializing Vertex AI (project: {project_id}, region: {region})...")
    vertexai.init(project=project_id, location=region)

    # ── 3. Build prompt & call Gemini ────────────────────────
    print(f"🤖 Calling Gemini ({GEMINI_MODEL})...")
    prompt = build_prompt(logs, source_files, test_files, failed_jobs)

    model = GenerativeModel(GEMINI_MODEL)
    response = model.generate_content(
        prompt,
        generation_config={
            "temperature": 0.1,      # Low temperature for precise analysis
            "max_output_tokens": 4096,
            "top_p": 0.95,
            "response_mime_type": "application/json",
            "response_schema": {
                "type": "OBJECT",
                "properties": {
                    "root_cause": {"type": "STRING"},
                    "failure_summary": {"type": "STRING"},
                    "failed_jobs": {"type": "STRING"},
                    "recommended_fix": {
                        "type": "OBJECT",
                        "properties": {
                            "file": {"type": "STRING"},
                            "original_code": {"type": "STRING"},
                            "fixed_code": {"type": "STRING"},
                            "description": {"type": "STRING"}
                        }
                    },
                    "confidence": {"type": "INTEGER"},
                    "explanation": {"type": "STRING"}
                },
                "required": ["root_cause", "failure_summary", "confidence"]
            }
        }
    )

    # ── 4. Parse response ────────────────────────────────────
    print("📝 Parsing AI response...")
    response_text = response.text
    result = parse_ai_response(response_text)

    # ── 5. Validate and enrich result ────────────────────────
    # Ensure all expected fields exist
    result.setdefault("root_cause", "Unknown")
    result.setdefault("failure_summary", "Unknown")
    result.setdefault("failed_jobs", failed_jobs)
    result.setdefault("recommended_fix", None)
    result.setdefault("confidence", 0)
    result.setdefault("explanation", "No explanation provided.")

    # Clamp confidence to 0-100
    result["confidence"] = max(0, min(100, int(result.get("confidence", 0))))

    # ── 6. Write output ──────────────────────────────────────
    print(f"💾 Writing analysis result to {output_file}...")
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)

    # ── 7. Print summary ─────────────────────────────────────
    print("\n" + "=" * 60)
    print("🤖 AI FAILURE ANALYSIS RESULT")
    print("=" * 60)
    print(f"📋 Summary:    {result['failure_summary']}")
    print(f"🔍 Root Cause: {result['root_cause']}")
    print(f"📊 Confidence: {result['confidence']}%")
    if result.get("recommended_fix"):
        fix = result["recommended_fix"]
        print(f"🔧 Fix File:   {fix.get('file', 'N/A')}")
        print(f"   Fix Desc:   {fix.get('description', 'N/A')}")
    else:
        print("🔧 Fix:        No automated fix available")

    if result["confidence"] >= CONFIDENCE_THRESHOLD:
        print(f"\n✅ Confidence ({result['confidence']}%) >= {CONFIDENCE_THRESHOLD}% → Auto-fix WILL be applied")
    else:
        print(f"\n⚠️  Confidence ({result['confidence']}%) < {CONFIDENCE_THRESHOLD}% → Manual fix required")
    print("=" * 60)

    return result


# ─────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="AI CI Failure Analyzer — Analyze CI failures with Gemini (Vertex AI)"
    )
    parser.add_argument(
        "--logs-file",
        required=True,
        help="Path to the CI failure logs file"
    )
    parser.add_argument(
        "--source-dir",
        default="src/",
        help="Path to the source code directory (default: src/)"
    )
    parser.add_argument(
        "--test-dir",
        default="tests/",
        help="Path to the test code directory (default: tests/)"
    )
    parser.add_argument(
        "--output-file",
        default="ai_analysis_result.json",
        help="Path to write the analysis result JSON (default: ai_analysis_result.json)"
    )

    args = parser.parse_args()

    try:
        analyze_failure(
            logs_file=args.logs_file,
            source_dir=args.source_dir,
            test_dir=args.test_dir,
            output_file=args.output_file,
        )
    except Exception as e:
        print(f"\n❌ AI Analyzer failed with error: {e}")
        traceback.print_exc()

        # Write a fallback result so the workflow can still post a comment
        fallback = {
            "root_cause": f"AI Analyzer script error: {str(e)}",
            "failure_summary": "The AI analyzer encountered an error during analysis.",
            "failed_jobs": os.environ.get("FAILED_JOBS", "Unknown"),
            "recommended_fix": None,
            "confidence": 0,
            "explanation": f"Error details: {traceback.format_exc()}"
        }
        with open(args.output_file, "w") as f:
            json.dump(fallback, f, indent=2)

        # Exit 0 so the workflow continues to post the error comment
        sys.exit(0)


if __name__ == "__main__":
    main()
