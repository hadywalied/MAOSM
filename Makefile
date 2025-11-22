# Makefile for MAOSM Project

.PHONY: help init install sync run test lint clean server install-dashboard dashboard clean-storage

# ------------------------------------------------
# OS Detection and Command Abstraction
# ------------------------------------------------

ifeq ($(OS),Windows_NT)
    # Windows Settings
    detected_OS := Windows
    SHELL := cmd.exe
    
    # Use Python for robust cleanup on Windows (avoids complex batch/powershell syntax issues)
    CLEAN_CMD = uv run python -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]; shutil.rmtree('.pytest_cache', ignore_errors=True)"
    
    # Clean storage but keep .gitkeep
    CLEAN_STORAGE_CMD = uv run python -c "import shutil, pathlib; target=pathlib.Path('storage'); [shutil.rmtree(p) for p in target.glob('*') if p.name != '.gitkeep' and p.is_dir()]; [p.unlink() for p in target.glob('*') if p.name != '.gitkeep' and p.is_file()]"
else
    # Linux/Unix Settings
    detected_OS := $(shell uname -s)
    
    CLEAN_CMD = find . -type d -name "__pycache__" -exec rm -rf {} + && rm -rf .pytest_cache
    
    # Clean storage but keep .gitkeep (using find to be safe)
    CLEAN_STORAGE_CMD = find storage -mindepth 1 -not -name ".gitkeep" -delete
endif

help:
	@echo "Makefile for MAOSM Project"
	@echo "Operating System detected: $(detected_OS)"
	@echo ""
	@echo "Usage:"
	@echo "  make init               - Initialize uv environment"
	@echo "  make install            - Install dependencies from pyproject.toml"
	@echo "  make sync               - Sync dependencies with pyproject.toml"
	@echo "  make run SCRIPT=...     - Run a Python script (e.g., make run SCRIPT=orchestrator/main.py)"
	@echo "  make test               - Run tests using pytest"
	@echo "  make lint               - Lint the codebase with ruff"
	@echo "  make clean              - Remove __pycache__ directories and .pytest_cache"
	@echo "  make clean-storage      - Remove contents of storage/ directory (preserves .gitkeep)"
	@echo "  make server             - Run the FastAPI application server"
	@echo "  make install-dashboard  - Install Node.js dependencies for the dashboard"
	@echo "  make dashboard          - Run the Next.js dashboard in development mode"
	@echo ""

init:
	uv init

install:
	uv pip install .[dev]

sync:
	uv pip sync .[dev]

run:
ifndef SCRIPT
	$(error SCRIPT is not set. Usage: make run SCRIPT=path/to/your/script.py)
endif
	uv run python $(SCRIPT)

test:
	uv run pytest

lint:
	uv run ruff check . --fix

clean:
	@echo "Cleaning up..."
	$(CLEAN_CMD)

clean-storage:
	@echo "Cleaning up storage..."
	$(CLEAN_STORAGE_CMD)

server:
	@echo "Starting FastAPI server..."
	uv run uvicorn maosm.orchestrator.main:app --host 127.0.0.1 --port 8000

install-dashboard:
	@echo "Installing dashboard dependencies..."
	cd maosm/dashboard && npm install

dashboard: install-dashboard
	@echo "Starting Next.js dashboard..."
	cd maosm/dashboard && npm run dev
