#!/usr/bin/env python3
"""
MAOSM Installation Script

One-click installation for Multi-Agent Orchestrator with Semantic Memory.
Automatically sets up dependencies, database, and configuration.
"""

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_step(message):
    """Print a step with formatting."""
    print(f"\n{Colors.OKBLUE}▶ {message}{Colors.ENDC}")


def print_success(message):
    """Print success message."""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_error(message):
    """Print error message."""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_warning(message):
    """Print warning message."""
    print(f"{Colors.WARNING}⚠ {message}{Colors.ENDC}")


def check_python_version():
    """Check if Python version is 3.11 or higher."""
    print_step("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print_error(f"Python 3.11+ is required. You have {version.major}.{version.minor}")
        return False
    print_success(f"Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_command(command, name, install_hint=None):
    """Check if a command exists."""
    if shutil.which(command):
        try:
            result = subprocess.run(
                [command, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            version = result.stdout.split('\n')[0] if result.stdout else "installed"
            print_success(f"{name}: {version}")
            return True
        except Exception:
            print_success(f"{name}: installed")
            return True
    else:
        print_error(f"{name} not found")
        if install_hint:
            print(f"   Install: {install_hint}")
        return False


def check_dependencies():
    """Check for required dependencies."""
    print_step("Checking dependencies...")
    
    all_ok = True
    
    # Check Node.js
    if not check_command("node", "Node.js", "https://nodejs.org/"):
        all_ok = False
    
    # Check npm
    if not check_command("npm", "npm"):
        all_ok = False
    
    # Check uv
    if not check_command("uv", "uv", "pip install uv"):
        all_ok = False
    
    return all_ok


def setup_env_file():
    """Create .env file from .env.example if it doesn't exist."""
    print_step("Setting up environment file...")
    
    env_path = Path(".env")
    env_example_path = Path(".env.example")
    
    if env_path.exists():
        print_warning(".env file already exists, skipping")
        return True
    
    if not env_example_path.exists():
        print_error(".env.example not found")
        return False
    
    try:
        shutil.copy(env_example_path, env_path)
        print_success("Created .env from .env.example")
        print_warning("⚠ Please edit .env to configure your LLM provider and API keys")
        return True
    except Exception as e:
        print_error(f"Failed to create .env: {e}")
        return False


def install_python_dependencies():
    """Install Python dependencies using uv."""
    print_step("Installing Python dependencies...")
    
    try:
        result = subprocess.run(
            ["uv", "pip", "install", ".[dev]"],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            print_success("Python dependencies installed")
            return True
        else:
            print_error("Failed to install Python dependencies")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print_error("Installation timed out")
        return False
    except Exception as e:
        print_error(f"Installation error: {e}")
        return False


def install_dashboard_dependencies():
    """Install dashboard dependencies using npm."""
    print_step("Installing dashboard dependencies...")
    
    dashboard_path = Path("maosm/dashboard")
    if not dashboard_path.exists():
        print_error("Dashboard directory not found")
        return False
    
    try:
        result = subprocess.run(
            ["npm", "install"],
            cwd=dashboard_path,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            print_success("Dashboard dependencies installed")
            return True
        else:
            print_error("Failed to install dashboard dependencies")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print_error("Installation timed out")
        return False
    except Exception as e:
        print_error(f"Installation error: {e}")
        return False


def run_database_migrations():
    """Run database migrations."""
    print_step("Running database migrations...")
    
    migration_script = Path("maosm/orchestrator/db/migrate_add_task_order.py")
    if not migration_script.exists():
        print_warning("Migration script not found, skipping")
        return True
    
    try:
        result = subprocess.run(
            ["uv", "run", "python", str(migration_script)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print_success("Database migrations completed")
            return True
        else:
            print_warning("Migration may have failed, but continuing...")
            return True
    except Exception as e:
        print_warning(f"Migration warning: {e}")
        return True


def create_storage_directories():
    """Create storage directories if they don't exist."""
    print_step("Creating storage directories...")
    
    storage_path = Path("storage")
    storage_path.mkdir(exist_ok=True)
    
    subdirs = ["logs", "artifacts", "scratch", "qdrant", "models"]
    for subdir in subdirs:
        (storage_path / subdir).mkdir(exist_ok=True)
    
    print_success("Storage directories created")
    return True


def print_completion_message():
    """Print installation completion message."""
    print(f"\n{Colors.OKGREEN}{Colors.BOLD}{'='*60}")
    print("  MAOSM Installation Complete!")
    print(f"{'='*60}{Colors.ENDC}\n")
    
    print(f"{Colors.OKCYAN}Next steps:{Colors.ENDC}")
    print(f"  1. Review and edit {Colors.BOLD}.env{Colors.ENDC} to configure your LLM provider")
    print(f"  2. Start the application:")
    print(f"     {Colors.BOLD}python launcher.py{Colors.ENDC}")
    print(f"  3. Open your browser to {Colors.BOLD}http://localhost:3000{Colors.ENDC}")
    print()
    print(f"{Colors.WARNING}Important:{Colors.ENDC}")
    print(f"  - Make sure your LLM provider (LM Studio, Ollama, etc.) is running")
    print(f"  - Configure API keys in .env if using external providers")
    print()


def main():
    """Main installation function."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}")
    print("╔═══════════════════════════════════════════════════════╗")
    print("║                                                       ║")
    print("║      MAOSM (Multi-Agent Orchestrator with SM)        ║")
    print("║                Installation Script                    ║")
    print("║                                                       ║")
    print("╚═══════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}\n")
    
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version.split()[0]}")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print_error("\nMissing dependencies. Please install them and try again.")
        sys.exit(1)
    
    # Setup .env
    setup_env_file()
    
    # Create storage directories
    create_storage_directories()
    
    # Install Python dependencies
    if not install_python_dependencies():
        print_error("\nFailed to install Python dependencies")
        sys.exit(1)
    
    # Install dashboard dependencies
    if not install_dashboard_dependencies():
        print_error("\nFailed to install dashboard dependencies")
        sys.exit(1)
    
    # Run migrations
    run_database_migrations()
    
    # Print completion message
    print_completion_message()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}Installation cancelled by user{Colors.ENDC}")
        sys.exit(1)
    except Exception as e:
        print_error(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
