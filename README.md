# ClaudeAndroidPlayground1

A Python project with automated requirement validation using Claude Code hooks.

## Pre-Commit Requirement Validation

This project uses an innovative approach to code quality: **every requirement has its own AI "defender"** that independently validates all code changes before they can be committed.

### Quick Start

1. **Install dependencies:**
   ```bash
   pip install anthropic
   ```

2. **Set your API key:**
   ```bash
   export ANTHROPIC_API_KEY="your-api-key-here"
   ```

3. **Run setup:**
   ```bash
   ./setup_hooks.sh
   ```

4. **Edit your requirements:**
   ```bash
   nano /home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt
   ```

### How It Works

When you (or Claude) commit changes:
- Each requirement is validated independently by Claude AI
- If ANY requirement fails, the commit is rejected with detailed feedback
- If ALL requirements pass, the commit succeeds

The requirements file is stored **outside the project** so Claude cannot access or modify it.

### Documentation

See [HOOKS_SETUP.md](HOOKS_SETUP.md) for complete documentation.

### Philosophy

Every requirement is like hiring a moron specifically tasked with defending ONLY that requirement. This ensures:
- No requirement goes undefended
- No shortcuts or workarounds
- No "forgetting" requirements
- Systematic, methodical validation
