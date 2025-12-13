# Contributing to Aetherius

Thank you for your interest in contributing to Aetherius! We welcome contributions from the community.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Create a feature branch** (`git checkout -b feature/your-feature`)
4. **Make your changes** and test thoroughly
5. **Run the test suite** (`pytest tests/ -v`)
6. **Commit your changes** with conventional commit format
7. **Push to your fork** and submit a pull request

## Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` → Minor version bump (new feature)
- `fix:` → Patch version bump (bug fix)
- `docs:`, `chore:`, `test:` → No version change
- `BREAKING CHANGE:` → Major version bump

## Backward Compatibility

When contributing, ensure backward compatibility:
- Use `AETHERIUS_COMPAT_MODE=1` to test v1.x API compatibility
- Add deprecation warnings (2-release grace period) before removing features
- Run `pytest tests/test_compat.py -v` to verify fork compatibility
- Update docs/CHANGELOG.md with all changes

## Development Guidelines

### Code Style
- Follow PEP 8 Python style guidelines
- Use descriptive variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and modular

### Testing
- All new features must include tests
- Maintain 100% test pass rate
- Run full test suite before submitting PR: `pytest tests/ -v`
- Add tests to appropriate category in `tests/` directory

### Security
- Never commit API keys, passwords, or sensitive data
- Use environment variables for configuration
- Follow encryption best practices
- Review `SECURITY.md` before security-related changes

## Pull Request Process

1. **Update documentation** - README.md, TESTING.md if applicable
2. **Ensure tests pass** - All tests must pass
3. **Describe your changes** - Clear PR description with context
4. **Link related issues** - Reference issue numbers if applicable
5. **Wait for review** - Maintainers will review and provide feedback

## Reporting Bugs

Use GitHub Issues with the following information:
- **Description** - Clear summary of the bug
- **Steps to Reproduce** - Detailed steps to replicate
- **Expected Behavior** - What should happen
- **Actual Behavior** - What actually happens
- **Environment** - Python version, OS, relevant details
- **Logs** - Error messages or stack traces

## Feature Requests

Open a GitHub Issue with:
- **Use case** - Why this feature is needed
- **Proposed solution** - How it could work
- **Alternatives** - Other approaches considered
- **Additional context** - Screenshots, examples, references

## Code of Conduct

- Be respectful and professional
- Welcome newcomers and provide constructive feedback
- Focus on collaboration and learning
- No harassment, discrimination, or inappropriate behavior

## Questions?

- Review existing documentation (README.md, SETUP.md, TESTING.md)
- Search existing issues and discussions
- Open a new issue with the "question" label

Thank you for contributing to Aetherius!
