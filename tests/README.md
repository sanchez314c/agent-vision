# Testing

## Running Tests

```bash
# Run all tests
pytest

# Run unit tests only
pytest tests/unit/

# Run with coverage
pytest --cov=src --cov-report=xml

# Run a specific test file
pytest tests/unit/test_integration.py

# Run with verbose output
pytest -v
```

## Test Structure

```
tests/
  test_quick_validation.py       # Quick smoke tests
  test_voice_metal.py            # Voice/metal integration tests
  unit/
    test_screenshot_fix.py       # Screenshot coordinate fix tests
    test_real_automation.py      # Automation module tests
    test_integration.py          # Integration tests
    test_full_pipeline.py        # End-to-end pipeline tests
    test_calculator_fix.py       # Calculator automation tests
    test_working_system.py       # System validation tests
```

## Configuration

Tests use `pytest-asyncio` with `asyncio_mode = "auto"` (set in `pyproject.toml`). External APIs are mocked in unit tests so CI runs without real API keys.

## CI/CD

Tests run automatically via GitHub Actions (`.github/workflows/ci.yml`) on:
- Push to main branch
- Pull request creation

The CI matrix tests across Python 3.9, 3.10, 3.11 on Ubuntu, macOS, and Windows.
