# Development Setup Guide

## Overview

This guide provides step-by-step instructions for setting up the Video Trimmer development environment.

## Prerequisites

### Required Software

1. **Node.js 18+**
   - Download from: https://nodejs.org/
   - Verify installation: `node --version`

2. **Python 3.11.x**
   - Download from: https://www.python.org/downloads/
   - Verify installation: `python --version`

3. **Rust Toolchain**
   - Install from: https://rustup.rs/
   - Verify installation: `rustc --version`

4. **FFmpeg**
   - Download from: https://ffmpeg.org/download.html
   - Add to PATH
   - Verify installation: `ffmpeg -version`

5. **Git**
   - Download from: https://git-scm.com/
   - Verify installation: `git --version`

### Optional Software

1. **VS Code**
   - Download from: https://code.visualstudio.com/

2. **Make**
   - Windows: Install via chocolatey or scoop
   - Verify installation: `make --version`

## Installation Steps

### 1. Clone Repository

```bash
git clone <repository-url>
cd VideoTrimmer
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 3. Install Backend Dependencies

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements-dev.txt
cd ..
```

### 4. Install Pre-commit Hooks

```bash
pre-commit install
```

### 5. Verify Installation

```bash
# Check frontend
cd frontend
npm run dev
# Should start development server on http://localhost:1420

# Check backend
cd backend
python -m uvicorn src.main:app --reload
# Should start API server on http://localhost:8000

# Run tests
cd backend
pytest
```

## Development Commands

### Using Make

```bash
# Show all available commands
make help

# Install all dependencies
make install

# Install development dependencies
make install-dev

# Start frontend development server
make frontend-dev

# Start backend development server
make backend-dev

# Run all tests
make test

# Run linting
make lint

# Format code
make format

# Clean build artifacts
make clean
```

### Manual Commands

#### Frontend

```bash
cd frontend

# Development
npm run dev

# Build
npm run build

# Lint
npm run lint

# Type check
npm run type-check
```

#### Backend

```bash
cd backend

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Development
python -m uvicorn src.main:app --reload

# Run tests
pytest

# Run tests with coverage
pytest --cov=src

# Lint
ruff check src/ tests/

# Format
ruff format src/ tests/

# Type check
mypy src/
```

## IDE Setup

### VS Code

#### Recommended Extensions

1. **Python** - Python language support
2. **TypeScript** - TypeScript language support
3. **ESLint** - JavaScript/TypeScript linting
4. **Prettier** - Code formatting
5. **Rust Analyzer** - Rust language support
6. **Tauri** - Tauri development support

#### Settings

Create `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/backend/venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.ruffEnabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true,
    "source.organizeImports": true
  },
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff"
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  }
}
```

### PyCharm

1. Open `backend` directory as project
2. Configure Python interpreter to use virtual environment
3. Enable pytest as test runner
4. Configure ruff as linter

## Project Structure After Setup

```
VideoTrimmer/
├── frontend/
│   ├── node_modules/        # npm dependencies
│   ├── src-tauri/
│   │   └── target/          # Rust build artifacts
│   └── dist/                # Built frontend
├── backend/
│   ├── venv/                # Python virtual environment
│   ├── .pytest_cache/       # pytest cache
│   ├── .mypy_cache/         # mypy cache
│   └── .ruff_cache/         # ruff cache
└── .git/                    # Git repository
```

## Common Issues

### Frontend Issues

**npm install fails**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf frontend/node_modules
cd frontend
npm install
```

**Vite server won't start**
```bash
# Check if port 1420 is in use
netstat -ano | findstr :1420

# Kill process if needed
taskkill /PID <process-id> /F
```

### Backend Issues

**pip install fails**
```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v
```

**pytest not found**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install pytest
pip install pytest
```

**Import errors**
```bash
# Ensure you're in the backend directory
cd backend

# Run with module path
python -m pytest
```

### Tauri Issues

**Rust compilation fails**
```bash
# Update Rust
rustup update

# Clean and rebuild
cd frontend/src-tauri
cargo clean
cargo build
```

**Tauri CLI not found**
```bash
# Install Tauri CLI
cargo install tauri-cli

# Or use npm
npm install -g @tauri-apps/cli
```

## Environment Variables

### Backend

Create `backend/.env`:

```env
# Application
APP_ENV=development
APP_DEBUG=true

# API
API_HOST=0.0.0.0
API_PORT=8000

# Logging
LOG_LEVEL=DEBUG
```

### Frontend

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

## Debugging

### Frontend Debugging

1. Open browser developer tools (F12)
2. Check console for errors
3. Use React Developer Tools extension
4. Check network tab for API calls

### Backend Debugging

1. Add print statements or use logging
2. Use Python debugger (pdb)
3. Check uvicorn output
4. Review pytest output for test failures

### Tauri Debugging

1. Check Rust compilation output
2. Use `println!` for debugging
3. Check Tauri logs in console
4. Use Rust debugger if needed

## Performance Tips

### Frontend

- Use React.memo for expensive components
- Implement lazy loading for routes
- Optimize images and assets
- Use production builds for testing

### Backend

- Use async/await for I/O operations
- Implement caching where appropriate
- Profile with cProfile
- Use connection pooling for databases

## Related Documents

- [Contributing Guidelines](CONTRIBUTING.md)
- [Architecture](ARCHITECTURE.md)
- [Project Structure](PROJECT_STRUCTURE.md)
