# Contributing Guidelines

## Overview

This document provides guidelines for contributing to the Video Trimmer project. These guidelines ensure consistency and quality across all contributions.

## Development Workflow

### 1. Setup Development Environment

```bash
# Clone repository
git clone <repository-url>
cd VideoTrimmer

# Install dependencies
make install-dev

# Install pre-commit hooks
pre-commit install
```

### 2. Create Feature Branch

```bash
# Update main branch
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/your-feature-name
```

### 3. Make Changes

- Follow coding standards (see below)
- Write tests for new functionality
- Update documentation as needed
- Keep commits small and focused

### 4. Test Changes

```bash
# Run all tests
make test

# Run linting
make lint

# Run formatting
make format
```

### 5. Commit Changes

```bash
# Stage changes
git add .

# Commit with conventional commit message
git commit -m "feat: add new feature"
```

### 6. Push and Create Pull Request

```bash
# Push branch
git push origin feature/your-feature-name

# Create pull request on GitHub
```

## Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```
feat(backend): add video analysis endpoint
fix(frontend): resolve video preview rendering issue
docs(api): update API documentation
test(backend): add unit tests for video service
```

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://peps.python.org/pep-0008/) style guide
- Use type hints for all function signatures
- Maximum line length: 88 characters (Black default)
- Use docstrings for all public functions and classes

```python
def process_video(input_path: str, output_path: str) -> bool:
    """Process a video file and generate output.

    Args:
        input_path: Path to input video file
        output_path: Path for output video file

    Returns:
        True if processing successful, False otherwise
    """
    # Implementation
    pass
```

### TypeScript (Frontend)

- Use TypeScript strict mode
- Use interfaces for object shapes
- Use PascalCase for components and interfaces
- Use camelCase for variables and functions

```typescript
interface VideoFile {
  id: string;
  name: string;
  path: string;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({ video }) => {
  // Implementation
};
```

### General

- Write self-documenting code
- Use meaningful variable and function names
- Keep functions small and focused
- Avoid magic numbers (use constants)
- Write comments for complex logic only

## Testing Guidelines

### Backend Tests

```python
# Unit test example
def test_video_processing():
    """Test video processing functionality."""
    # Arrange
    input_path = "test_video.mp4"
    expected = True

    # Act
    result = process_video(input_path, "output.mp4")

    # Assert
    assert result == expected
```

### Frontend Tests

```typescript
// Component test example
describe('VideoPlayer', () => {
  it('renders video element', () => {
    render(<VideoPlayer video={mockVideo} />);
    expect(screen.getByRole('video')).toBeInTheDocument();
  });
});
```

## Documentation Guidelines

### Code Documentation

- Add docstrings to all public APIs
- Include type information
- Provide usage examples

### Project Documentation

- Update relevant documentation when adding features
- Keep README.md up to date
- Add entries to CHANGELOG.md

## Pull Request Process

### Before Submitting

1. Ensure all tests pass
2. Run linting and formatting
3. Update documentation
4. Add changelog entry

### PR Description

Include:
- Description of changes
- Related issue numbers
- Testing performed
- Screenshots (if UI changes)

### Review Process

1. Automated checks must pass
2. At least one review required
3. Address all review comments
4. Maintain clean commit history

## Issue Reporting

### Bug Reports

Include:
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details
- Screenshots if applicable

### Feature Requests

Include:
- Use case description
- Proposed solution
- Alternatives considered
- Additional context

## Code Review Guidelines

### For Reviewers

- Be respectful and constructive
- Focus on code quality
- Suggest improvements
- Approve when satisfied

### For Authors

- Respond to all comments
- Make requested changes
- Explain decisions when needed
- Thank reviewers

## Development Environment

### Required Tools

- Git
- Node.js 18+
- Python 3.11.x
- Rust toolchain
- FFmpeg

### Recommended Tools

- VS Code with extensions:
  - Python
  - TypeScript
  - ESLint
  - Prettier
  - Rust Analyzer

## Getting Help

- Check documentation first
- Search existing issues
- Ask questions in discussions
- Join community channels

## Related Documents

- [Development Setup](DEVELOPMENT_SETUP.md)
- [Architecture](ARCHITECTURE.md)
- [Project Structure](PROJECT_STRUCTURE.md)
