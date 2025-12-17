#!/usr/bin/env python3
"""
Pre-commit hook that validates changes against project requirements.

This hook reads a list of requirements from a protected location and validates
each one independently using Claude AI. The requirements file is stored outside
the project to prevent Claude from accessing or modifying it.

Each requirement acts as an independent "defender" that must approve the changes.
"""

import os
import sys
import subprocess
import json
from anthropic import Anthropic


# Protected requirements file location (outside the project)
REQUIREMENTS_FILE = "/home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt"


def get_staged_diff():
    """Get the diff of staged changes."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error getting diff: {e}"


def read_requirements():
    """Read requirements from protected file, one per line."""
    if not os.path.exists(REQUIREMENTS_FILE):
        return []

    with open(REQUIREMENTS_FILE, 'r') as f:
        # Each line is a requirement, skip empty lines and comments
        requirements = [
            line.strip()
            for line in f
            if line.strip() and not line.strip().startswith('#')
        ]
    return requirements


def validate_requirement(diff_content, requirement, requirement_number, total_requirements):
    """
    Validate a single requirement using Claude API.

    Returns (passed: bool, feedback: str)
    """
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    prompt = f"""You are a requirement validator. Your ONLY job is to check if the following code changes violate a specific requirement.

REQUIREMENT #{requirement_number}/{total_requirements}:
{requirement}

CODE CHANGES:
{diff_content}

Analyze the changes and determine if they violate this requirement.

Respond with ONLY a JSON object in this exact format:
{{
    "passed": true/false,
    "reasoning": "Brief explanation of why this requirement was met or violated"
}}

Be strict and thorough. If the changes violate this requirement in any way, set passed to false.
If the changes don't violate this requirement (or are irrelevant to it), set passed to true.
"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        response_text = message.content[0].text

        # Parse JSON response
        try:
            result = json.loads(response_text)
            return result.get("passed", False), result.get("reasoning", "No reasoning provided")
        except json.JSONDecodeError:
            # If not valid JSON, try to extract the important parts
            if "true" in response_text.lower() and "passed" in response_text.lower():
                return True, response_text
            else:
                return False, f"Could not parse response: {response_text}"

    except Exception as e:
        return False, f"Error calling Claude API: {str(e)}"


def main():
    """Main hook execution."""

    # Check if API key is available
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY environment variable not set", file=sys.stderr)
        print("The pre-commit hook requires Claude API access to validate requirements.", file=sys.stderr)
        sys.exit(1)

    # Get the staged changes
    diff_content = get_staged_diff()

    if not diff_content or diff_content.strip() == "":
        # No changes to validate
        print("No staged changes to validate.")
        sys.exit(0)

    # Read requirements
    requirements = read_requirements()

    if not requirements:
        print(f"WARNING: No requirements found in {REQUIREMENTS_FILE}")
        print("Proceeding without validation.")
        sys.exit(0)

    print(f"\n{'='*70}")
    print(f"VALIDATING CHANGES AGAINST {len(requirements)} REQUIREMENTS")
    print(f"{'='*70}\n")

    # Validate each requirement independently
    total = len(requirements)
    for i, requirement in enumerate(requirements, 1):
        print(f"[{i}/{total}] Validating requirement #{i}...")

        passed, feedback = validate_requirement(diff_content, requirement, i, total)

        if not passed:
            print(f"\n{'='*70}")
            print(f"❌ COMMIT REJECTED - REQUIREMENT #{i} VIOLATED")
            print(f"{'='*70}")
            print(f"\nRequirement #{i}: {requirement}")
            print(f"\nValidation Feedback:")
            print(feedback)
            print(f"\n{'='*70}")
            print("\nPlease fix the issues and try committing again.")
            print(f"{'='*70}\n")
            sys.exit(1)
        else:
            print(f"  ✓ Requirement #{i} satisfied")
            print(f"    Reasoning: {feedback}")

    # All requirements passed
    print(f"\n{'='*70}")
    print(f"✅ ALL {total} REQUIREMENTS SATISFIED")
    print(f"{'='*70}\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
