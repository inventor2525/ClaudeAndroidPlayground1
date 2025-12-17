#!/bin/bash
# Setup script for Claude Code pre-commit requirement validation

set -e

echo "================================================"
echo "Claude Code Pre-Commit Hook Setup"
echo "================================================"
echo ""

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 is required but not found"
    exit 1
fi
echo "✓ Python 3 found: $(python3 --version)"

# Check for Anthropic API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "❌ WARNING: ANTHROPIC_API_KEY environment variable not set"
    echo ""
    echo "The hook requires an Anthropic API key to function."
    echo "Please set it in your environment:"
    echo ""
    echo "  export ANTHROPIC_API_KEY='your-api-key-here'"
    echo ""
    echo "Add this to your ~/.bashrc or ~/.zshrc to make it permanent."
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ ANTHROPIC_API_KEY is set"
fi

# Check/install anthropic package
echo ""
echo "Checking for anthropic Python package..."
if ! python3 -c "import anthropic" 2>/dev/null; then
    echo "❌ anthropic package not found"
    read -p "Install it now? (y/N) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pip install anthropic
    else
        echo "Please install manually: pip install anthropic"
        exit 1
    fi
else
    echo "✓ anthropic package found"
fi

# Verify hook files exist
echo ""
echo "Verifying hook files..."
if [ ! -f ".claude/hooks/pre-commit.py" ]; then
    echo "❌ ERROR: .claude/hooks/pre-commit.py not found"
    exit 1
fi
echo "✓ Pre-commit hook script found"

if [ ! -f ".claude/hooks.json" ]; then
    echo "❌ ERROR: .claude/hooks.json not found"
    exit 1
fi
echo "✓ Hook configuration found"

# Make hook executable
chmod +x .claude/hooks/pre-commit.py
echo "✓ Hook script is executable"

# Check requirements file
REQUIREMENTS_FILE="/home/user/.project-requirements/ClaudeAndroidPlayground1/requirements.txt"
if [ ! -f "$REQUIREMENTS_FILE" ]; then
    echo ""
    echo "⚠️  WARNING: Requirements file not found at:"
    echo "   $REQUIREMENTS_FILE"
    echo ""
    read -p "Create example requirements file? (y/N) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        mkdir -p "$(dirname "$REQUIREMENTS_FILE")"
        cat > "$REQUIREMENTS_FILE" << 'EOF'
# Project Requirements - Each line is an independent requirement
# Each requirement will be validated separately using Claude AI

All Python code must include type hints for function parameters and return values
All functions must have docstrings
No hardcoded credentials or API keys in the code
EOF
        echo "✓ Created example requirements file"
        echo "  Edit it at: $REQUIREMENTS_FILE"
    fi
else
    echo "✓ Requirements file found"
    echo "  Location: $REQUIREMENTS_FILE"
    REQUIREMENT_COUNT=$(grep -v '^#' "$REQUIREMENTS_FILE" | grep -v '^$' | wc -l)
    echo "  Requirements: $REQUIREMENT_COUNT"
fi

echo ""
echo "================================================"
echo "✅ Setup Complete!"
echo "================================================"
echo ""
echo "The pre-commit hook is now active."
echo "Every commit will be validated against your requirements."
echo ""
echo "To edit requirements:"
echo "  nano $REQUIREMENTS_FILE"
echo ""
echo "To test the hook:"
echo "  1. Create a test file: echo 'print(\"test\")' > test.py"
echo "  2. Stage it: git add test.py"
echo "  3. Commit it: git commit -m 'test'"
echo "  4. Watch the validation process!"
echo ""
echo "See HOOKS_SETUP.md for detailed documentation."
echo ""
