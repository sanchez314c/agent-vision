# Contributing to AgentVISION

Thank you for your interest in contributing to AgentVISION! This document outlines the guidelines for contributing to this AI-powered automation system.

## 🚀 Quick Start for Contributors

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Set up development environment**:
   ```bash
   # Install dependencies
   pip install -r requirements.txt

   # For voice features (optional)
   pip install openai-whisper sounddevice soundfile torch torchaudio

   # Set up environment
   cp .env.example .env
   # Add your API keys to .env
   ```
4. **Run the application** to verify setup:
   ```bash
   python src/app.py
   ```

## 🛠 Development Guidelines

### Code Style
- **Python**: Follow PEP 8 standards
- **Line Length**: 100 characters (configured in pyproject.toml)
- **Formatting**: Use `black` for code formatting
- **Import Sorting**: Use `isort` with black profile
- **Type Hints**: Use mypy for type checking

### Code Quality Tools
```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/

# Run tests
pytest
```

### Project Structure
- `src/` - Core application code
  - `agents/` - AI agent implementations
  - `core/` - Core automation and vision modules
  - `tools/` - Utility tools and helpers
  - `operate/` - Operating system interaction layer
- `tests/` - Unit and integration tests
- `config/` - Configuration files
- `scripts/` - Build and utility scripts
- `docs/` - User documentation
- `dev/` - Development resources and technical docs

## 🐛 Bug Reports

When reporting bugs, please include:
- **Environment**: OS, Python version, dependency versions
- **Steps to Reproduce**: Clear, numbered steps
- **Expected Behavior**: What should happen
- **Actual Behavior**: What actually happens
- **Logs**: Relevant error messages or log output
- **Screenshots**: For UI-related issues

Use the bug report template in `.github/ISSUE_TEMPLATE/`

## 🚀 Feature Requests

For feature requests, please:
- **Check existing issues** to avoid duplicates
- **Describe the use case** and why it's valuable
- **Provide examples** of how it would work
- **Consider implementation** - any technical constraints?

## 🔧 Pull Requests

### Before Submitting
1. **Create an issue** to discuss the change
2. **Fork and create a branch** from `main`
3. **Write tests** for new functionality
4. **Update documentation** as needed
5. **Follow code style** guidelines
6. **Test your changes** thoroughly

### PR Requirements
- [ ] Tests pass (`pytest`)
- [ ] Code is formatted (`black`, `isort`)
- [ ] Type checking passes (`mypy`)
- [ ] Linting passes (`flake8`)
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated

### PR Description
Please include:
- **Summary** of changes
- **Issue reference** (fixes #123)
- **Testing** performed
- **Breaking changes** if any

## 🧪 Testing

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_vision_ai.py
```

### Test Categories
- **Unit Tests**: Test individual components
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows

### Writing Tests
- Use descriptive test names
- Follow AAA pattern (Arrange, Act, Assert)
- Mock external dependencies (APIs, file system)
- Test both success and failure cases

## 🏗 Architecture Guidelines

### Core Principles
1. **Modularity**: Keep components loosely coupled
2. **Testability**: Design for easy testing
3. **Configuration**: Use config files, not hard-coded values
4. **Error Handling**: Graceful failure with meaningful messages
5. **Performance**: Consider latency and resource usage

### AI Integration
- **Vision Models**: Multiple providers supported -- Anthropic Claude, OpenAI GPT-4V, Ollama local models (e.g. LLaVA), and Z.ai/ZhipuAI GLM
- **Speech Processing**: Uses Whisper for audio
- **Automation**: Keep human oversight in the loop
- **Privacy**: Process sensitive data locally when possible

### Adding New Features
1. **Design First**: Consider architecture impact
2. **Test-Driven**: Write tests before implementation
3. **Documentation**: Update relevant docs
4. **Configuration**: Make features configurable
5. **Backwards Compatibility**: Avoid breaking changes

## 📚 Documentation

### Types of Documentation
- **README.md**: Quick start and overview
- **docs/**: User-facing documentation
- **dev/**: Technical documentation
- **Code Comments**: For complex logic
- **Docstrings**: For all public functions

### Documentation Standards
- **Clear and Concise**: Easy to understand
- **Examples**: Include code examples
- **Up-to-Date**: Keep in sync with code
- **Accessible**: Consider different skill levels

## 🤝 Community

### Communication
- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and general discussion
- **Pull Requests**: For code review and collaboration

### Code of Conduct
- Be respectful and inclusive
- Focus on constructive feedback
- Help newcomers get started
- Celebrate contributions of all sizes

## 🚨 Security

### Reporting Security Issues
- **DO NOT** create public issues for security vulnerabilities
- Email security concerns to the maintainers
- Include details but avoid public disclosure until patched

### Security Considerations
- **API Keys**: Never commit credentials
- **Input Validation**: Sanitize all user inputs
- **Permissions**: Follow principle of least privilege
- **Dependencies**: Keep dependencies updated

## 📋 Release Process

### Version Numbering
- Follow [Semantic Versioning](https://semver.org/)
- `MAJOR.MINOR.PATCH` format
- Breaking changes increment MAJOR
- New features increment MINOR
- Bug fixes increment PATCH

### Release Checklist
- [ ] Update version in pyproject.toml
- [ ] Update CHANGELOG.md
- [ ] Test on all platforms
- [ ] Create GitHub release
- [ ] Update documentation

## 🎯 Development Focus Areas

Current priorities for contributions:
- **Cross-Platform Support**: Better Windows/Linux compatibility
- **Performance**: Optimize vision processing pipeline
- **Voice Commands**: Expand command vocabulary
- **Error Handling**: More robust error recovery
- **Testing**: Increase test coverage
- **Documentation**: User guides and tutorials

## 💡 Getting Help

- **Documentation**: Check docs/ folder first
- **Issues**: Search existing GitHub issues
- **Code**: Read through src/ to understand architecture
- **Tests**: Look at tests/ for usage examples

Thank you for contributing to AgentVISION! 🚀