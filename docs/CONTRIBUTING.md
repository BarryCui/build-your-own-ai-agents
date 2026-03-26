# Contributing to Build Your Own AI Agent

Thank you for your interest in contributing! This project thrives on community contributions.

## Ways to Contribute

- 🐛 **Bug Fixes** - Found a bug? Fix it and submit a PR
- 📚 **New Chapters** - Have an agent idea? Add a new chapter
- 📖 **Improved Documentation** - Make explanations clearer, add examples
- 💡 **Better Examples** - Real-world use cases, additional patterns
- 🧪 **Tests** - Add test coverage for existing code
- 🎨 **Better Demos** - Improve the interactive demos

## Development Setup

```bash
# 1. Fork the repository on GitHub

# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/build-your-own-ai-agent.git
cd build-your-own-ai-agent

# 3. Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create a branch for your changes
git checkout -b feature/amazing-feature

# 6. Make your changes and commit
git commit -m 'Add some amazing feature'

# 7. Push to your fork
git push origin feature/amazing-feature

# 8. Open a Pull Request on GitHub
```

## Code Style

- Use meaningful variable and function names
- Add docstrings explaining THEORY (not just WHAT)
- Keep functions focused and small
- Use type hints where appropriate
- Follow PEP 8 guidelines

## Commit Messages

Format: `<type>: <description>`

Types:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Formatting, missing semicolons, etc.
- `refactor:` - Code refactoring
- `test:` - Adding tests

Examples:
```
feat: Add multi-modal agent chapter
fix: Handle missing API key gracefully
docs: Explain ReAct pattern in chapter 2
```

## Pull Request Process

1. Update the README.md if you add new chapters
2. Update relevant documentation
3. Add yourself to CONTRIBUTORS.md if you want
4. Wait for review — we'll get back to you within 48 hours
5. Once approved, squash and merge!

## New Chapter Guidelines

If adding a new chapter:

```
CHAPTERS/XX-name/
├── README.md      # Chapter overview, what you'll learn, how to run
├── demo.html      # Interactive browser demo
└── code.py        # The Python implementation

Requirements:
- System prompt should set context for the agent type
- Comments should explain THEORY and WHY, not just WHAT
- Include error handling
- Include demo mode for when API key isn't set
```

## Questions?

Open an issue on GitHub or reach out. We're happy to help!
