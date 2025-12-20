# Claude Code Pre-Commit Requirements Validation

## Overview

This project uses Claude Code hooks to validate all code changes against a list of requirements before allowing commits. Each requirement is validated independently by its own AI "defender" to ensure nothing slips through the cracks.

## Philosophy: The Moron Defender

Every requirement in this project is like hiring a moron specifically tasked with defending ONLY that specific requirement. This ensures:

- **No requirement goes undefended** - Each has its own dedicated validator
- **No conflicts of interest** - Each validator only cares about one thing
- **No shortcuts** - Claude cannot see or modify the requirements
- **No assumptions** - Every change is validated against every requirement

## How It Works

### 1. Requirements Storage

Requirements are stored **OUTSIDE the project** at:
```
/home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt
```

This location is:
- Not visible to Claude Code during normal operation
- Not in the git repository
- Protected by .gitignore
- Only accessible to the pre-commit hook

### 2. Pre-Commit Hook

When you (or Claude) attempt to commit changes:

1. The `.claude/hooks/pre-commit.py` hook executes
2. It reads the staged git diff
3. It loads ALL requirements from the protected file
4. For EACH requirement independently:
   - Calls Claude API to validate the diff against that requirement
   - Gets a pass/fail result with reasoning
5. If ANY requirement fails:
   - **COMMIT IS REJECTED**
   - Detailed feedback is provided
   - Claude receives the feedback and must fix the issues
6. If ALL requirements pass:
   - **COMMIT IS ALLOWED**
   - Success message is shown

### 3. No Sneaking

Claude cannot:
- Read the requirements file (it's outside the project)
- Modify the requirements file
- Bypass the validation
- See future requirements before they're checked
- Batch-optimize for multiple requirements

Each requirement is evaluated in isolation, ensuring independent validation.

## Setup Requirements

### Prerequisites

1. **Anthropic API Key**: The hook uses Claude AI for validation
   ```bash
   export ANTHROPIC_API_KEY="your-api-key-here"
   ```

   Add this to your `~/.bashrc` or `~/.zshrc` to make it permanent.

2. **Python 3**: The hook is written in Python
   ```bash
   python3 --version  # Should be 3.7+
   ```

3. **Anthropic Python SDK**:
   ```bash
   pip install anthropic
   ```

## Managing Requirements

### Editing Requirements

Edit the requirements file directly:
```bash
nano /home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt
```

### Requirement Format

Each requirement should be:
- **One per line**
- **Clear and specific**
- **Independently checkable**
- **Not dependent on other requirements**

Good requirements:
```
All functions must have type hints
No hardcoded credentials in code
All user input must be validated
```

Bad requirements:
```
Code should be good  # Too vague
Follow all best practices  # Too broad
Requirements 1-5 must pass  # Dependent on others
```

### Comments

Lines starting with `#` are ignored:
```
# This is a comment
This is a requirement  # This is also a requirement (inline comments not supported)
```

## Testing the Hook

You can test the hook without Claude:

1. Create a test Python file:
   ```bash
   echo "print('hello')" > test.py
   git add test.py
   ```

2. Try to commit:
   ```bash
   git commit -m "test"
   ```

3. Watch the validation process run through each requirement

## Disabling the Hook Temporarily

If you need to bypass the hook (NOT RECOMMENDED):
```bash
git commit --no-verify -m "emergency commit"
```

## Hook Files

The hook system consists of:

- `.claude/hooks.json` - Hook configuration (registers the pre-commit hook)
- `.claude/hooks/pre-commit.py` - The validation script
- `/home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt` - Requirements (PROTECTED)

## Security Notes

1. **API Key**: Keep your `ANTHROPIC_API_KEY` secure
2. **Requirements File**: Only you can edit it, Claude cannot access it
3. **Hook Bypass**: The `--no-verify` flag exists but defeats the purpose
4. **Cost**: Each commit validation uses Claude API calls (one per requirement)

## Troubleshooting

### Hook doesn't run

- Check `.claude/hooks.json` exists
- Verify `pre-commit.py` is executable: `chmod +x .claude/hooks/pre-commit.py`
- Ensure you're using a Claude Code version that supports hooks

### API errors

- Verify `ANTHROPIC_API_KEY` is set: `echo $ANTHROPIC_API_KEY`
- Check your API key is valid and has credits
- Ensure `anthropic` package is installed: `pip install anthropic`

### Requirements not found

- Check the file exists: `ls -la /home/user/.project-requirements/ClaudeAndroidPlayground1/`
- Verify the path in `pre-commit.py` matches your setup
- Ensure you have read permissions on the file

### Hook always passes/fails

- Check requirements file format (one requirement per line)
- Verify requirements are specific and clear
- Test with simple requirements first
- Check hook output for error messages

## Cost Considerations

Each commit validation:
- Makes N API calls (where N = number of requirements)
- Uses Claude Sonnet 4.5 (mid-tier pricing)
- Typically uses ~1000 tokens per requirement

For 10 requirements, expect ~10,000 tokens per commit validation.

## Best Practices

1. **Start small**: Begin with 5-10 critical requirements
2. **Be specific**: Vague requirements lead to inconsistent validation
3. **Test changes**: Make small commits to catch issues early
4. **Review feedback**: When a requirement fails, understand why
5. **Evolve requirements**: Add new ones as your project needs grow

## Example Workflow

1. You edit requirements file to add: "All functions must log their execution time"
2. Claude writes code without knowing about this new requirement
3. Claude attempts to commit
4. Pre-commit hook runs and checks all requirements
5. New requirement fails: "Function `calculate()` doesn't log execution time"
6. Commit is rejected with detailed feedback
7. Claude receives the feedback and adds execution time logging
8. Claude commits again
9. All requirements pass
10. Commit succeeds

This ensures Claude cannot "forget" or "ignore" requirements - each one gets its dedicated defense.

## Philosophy in Action

Traditional validation:
- Claude sees all requirements upfront
- Might optimize for some, forget others
- Can get overwhelmed with long lists
- May skip "obvious" requirements

Moron Defender validation:
- Each requirement is validated independently
- No requirement can be forgotten
- No requirement is "obvious" - all are checked
- Claude gets specific feedback on failures
- Systematic, methodical, bulletproof

## Conclusion

This setup ensures that your project requirements are **enforced**, not just **suggested**. Claude must satisfy every requirement defender before any code is committed. No exceptions, no shortcuts, no forgetting.

Happy coding! 🛡️
