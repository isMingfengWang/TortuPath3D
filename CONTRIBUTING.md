# Contributing to TortuPath3D

We welcome contributions to TortuPath3D! This document provides guidelines for contributing to the project.

## Table of Contents

- [Code of Conduct](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#code-of-conduct)
- [Getting Started](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#getting-started)
- [Development Setup](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#development-setup)
- [Making Contributions](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#making-contributions)
- [Coding Standards](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#coding-standards)
- [Testing](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#testing)
- [Documentation](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#documentation)
- [Submitting Changes](https://claude.ai/chat/c1b87fd6-2b1a-4706-a42e-e976c523d1a2#submitting-changes)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

### Our Standards

- Be respectful and inclusive
- Focus on constructive feedback
- Accept responsibility for mistakes
- Show empathy towards other contributors
- Prioritize the community's best interests

## Getting Started

1. **Fork the repository** on GitHub

2. Clone your fork

    locally:

   ```bash
   git clone https://github.com/yourusername/tortupath3d.gitcd tortupath3d
   ```

3. Add the upstream remote

   :

   ```bash
   git remote add upstream https://github.com/originalowner/tortupath3d.git
   ```

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git
- A code editor with Python support

### Installation

1. **Create a virtual environment**:

   ```bash
   python -m venv tortupath3d-dev
   source tortupath3d-dev/bin/activate  # On Windows: tortupath3d-dev\Scripts\activate
   ```

2. **Install in development mode**:

   ```bash
   pip install -e ".[dev]"
   ```

3. **Install pre-commit hooks**:

   ```bash
   pre-commit install
   ```

### Verify Installation

Run the test suite to ensure everything is working:

```bash
pytest tests/
```

## Making Contributions

### Types of Contributions

We welcome various types of contributions:

- **Bug fixes**
- **Feature additions**
- **Documentation improvements**
- **Performance optimizations**
- **Test coverage improvements**
- **Example scripts and tutorials**

### Before You Start

1. **Check existing issues** to avoid duplicate work
2. **Open an issue** for significant changes to discuss the approach
3. **Keep changes focused** - one feature/fix per pull request

## Coding Standards

### Code Style

We use several tools to maintain code quality:

- **Black**: Code formatting
- **Flake8**: Linting
- **mypy**: Type checking
- **isort**: Import sorting

Run all checks:

```bash
black tortupath3d/
flake8 tortupath3d/
mypy tortupath3d/
isort tortupath3d/
```

### Code Guidelines

1. **Follow PEP 8** style guidelines
2. **Use type hints** for all function signatures
3. **Write docstrings** for all public functions and classes
4. **Keep functions focused** and reasonably sized
5. **Use meaningful variable names**
6. **Add comments** for complex algorithms

### Docstring Format

Use Google-style docstrings:

```python
def calculate_tortuosity(path: List[Tuple[int, int, int]]) -> float:
    """Calculate tortuosity from a 3D path.
    
    Args:
        path: List of 3D coordinates representing the path
        
    Returns:
        Tortuosity value (path_length / straight_distance)
        
    Raises:
        ValueError: If path is empty or invalid
        
    Example:
        >>> path = [(0, 0, 0), (1, 0, 0), (2, 0, 0)]
        >>> tortuosity = calculate_tortuosity(path)
        >>> print(f"Tortuosity: {tortuosity:.3f}")
    """
```

## Testing

### Test Structure

Tests are organized in the `tests/` directory:

```
tests/
├── test_calculator.py      # Main calculator tests
├── test_pathfinding.py     # BFS algorithm tests
├── test_utils.py           # Utility function tests
├── fixtures/               # Test data files
└── conftest.py            # Pytest configuration
```

### Writing Tests

1. **Write tests for new features**
2. **Update tests for modified code**
3. **Use descriptive test names**
4. **Include edge cases**
5. **Use fixtures for test data**

Example test:

```python
def test_calculate_path_length_simple():
    """Test path length calculation with simple straight path."""
    path = [(0, 0, 0), (1, 0, 0), (2, 0, 0)]
    expected_length = 2.0
    
    actual_length = TortuosityCalculator.calculate_path_length(path)
    
    assert abs(actual_length - expected_length) < 1e-6
```

### Running Tests

Run all tests:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=tortupath3d --cov-report=html
```

Run specific tests:

```bash
pytest tests/test_calculator.py::TestTortuosityCalculator::test_load_binary_image
```

## Documentation

### Code Documentation

- **Docstrings**: Document all public functions and classes
- **Type hints**: Use comprehensive type annotations
- **Comments**: Explain complex algorithms and business logic

### User Documentation

- **README**: Keep examples up-to-date
- **API Documentation**: Auto-generated from docstrings
- **Tutorials**: Add example notebooks for new features

### Building Documentation

```bash
cd docs/
make html
```

## Submitting Changes

### Commit Guidelines

1. **Write clear commit messages**:

   ```
   Add feature: Implement anisotropy analysis
   
   - Add calculate_anisotropy() method to TortuosityCalculator
   - Include statistical tests for directional differences
   - Update documentation with usage examples
   
   Closes #42
   ```

2. **Keep commits atomic** - one logical change per commit

3. **Reference issues** in commit messages when applicable

### Pull Request Process

1. **Update your branch**:

   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run all checks**:

   ```bash
   black tortupath3d/
   flake8 tortupath3d/
   mypy tortupath3d/
   pytest
   ```

3. **Push to your fork**:

   ```bash
   git push origin feature-branch-name
   ```

4. **Create a pull request** with:

   - Clear description of changes
   - Reference to related issues
   - Screenshots for UI changes
   - Testing performed

### Pull Request Template

```markdown
## Description
Brief description of changes made.

## Related Issues
Fixes #123

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Other (please describe):

## Testing
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] Manual testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

### Review Process

1. **Automated checks** must pass
2. **At least one maintainer** review required
3. **Address feedback** promptly
4. **Squash commits** if requested
5. **Update documentation** as needed

## Performance Considerations

When contributing performance improvements:

1. **Benchmark changes** with realistic data
2. **Profile code** to identify bottlenecks
3. **Consider memory usage** for large datasets
4. **Test with various problem sizes**
5. **Document performance characteristics**

## Release Process

Maintainers handle releases, but contributors should:

1. **Update version numbers** in relevant files
2. **Update CHANGELOG.md** with notable changes
3. **Ensure compatibility** with supported Python versions
4. **Test installation** from built packages

## Getting Help

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Documentation**: Check existing docs first
- **Contact maintainers**: For sensitive issues

## Recognition

Contributors are recognized in:

- **CONTRIBUTORS.md** file
- **Release notes** for significant contributions
- **Paper acknowledgments** for research contributions

Thank you for contributing to TortuPath3D! 🎉