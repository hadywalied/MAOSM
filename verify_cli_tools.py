"""
Verification script for CLI coding assistant integration.
Checks if CLI tools are installed and properly configured.
"""
import sys
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from maosm.orchestrator.config import settings


def check_cli_installed(cli_name: str, executable: str) -> bool:
    """
    Check if a CLI tool is installed and accessible.
    
    Args:
        cli_name: Display name of the CLI tool
        executable: Executable name to check
        
    Returns:
        True if installed and accessible
    """
    try:
        result = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            timeout=5,
            text=True
        )
        if result.returncode == 0:
            print(f"✓ {cli_name} is installed")
            print(f"  Version info: {result.stdout.strip()[:100]}")
            return True
        else:
            print(f"✗ {cli_name} is not accessible (return code: {result.returncode})")
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ {cli_name} version check timed out")
        return False
    except FileNotFoundError:
        print(f"✗ {cli_name} is NOT installed")
        print(f"  Install with: npm install -g @{cli_name.lower().replace(' ', '-')}")
        return False
    except Exception as e:
        print(f"✗ Error checking {cli_name}: {e}")
        return False


def check_config(name: str, value: any, is_enabled: bool) -> bool:
    """Check if configuration is set."""
    if is_enabled:
        if value:
            print(f"✓ {name} is configured")
            # Don't print full API key for security
            if "API_KEY" in name:
                masked = value[:8] + "..." if len(value) > 8 else "***"
                print(f"  Value: {masked}")
            return True
        else:
            print(f"⚠ {name} is NOT set (required when enabled)")
            return False
    else:
        print(f"○ {name} is disabled")
        return True


def main():
    """Run verification checks."""
    print("=" * 60)
    print("MAOSM CLI Coding Assistants - Verification Script")
    print("=" * 60)
    print()
    
    # Check CLI installations
    print("Checking CLI Tool Installations:")
    print("-" * 60)
    codex_installed = check_cli_installed("Codex CLI", "codex")
    claude_installed = check_cli_installed("Claude Code CLI", "claude")
    gemini_installed = check_cli_installed("Gemini CLI", "gemini")
    print()
    
    # Check configuration
    print("Checking Configuration:")
    print("-" * 60)
    
    # Codex
    print(f"\nCodex CLI (ENABLE_CODEX_CLI={settings.ENABLE_CODEX_CLI}):")
    if settings.ENABLE_CODEX_CLI:
        check_config("OPENAI_API_KEY", settings.OPENAI_API_KEY, True)
        if not codex_installed:
            print("  ⚠ Warning: Codex CLI is enabled but not installed!")
    
    # Claude
    print(f"\nClaude Code CLI (ENABLE_CLAUDE_CODE={settings.ENABLE_CLAUDE_CODE}):")
    if settings.ENABLE_CLAUDE_CODE:
        check_config("ANTHROPIC_API_KEY", settings.ANTHROPIC_API_KEY, True)
        if not claude_installed:
            print("  ⚠ Warning: Claude Code is enabled but not installed!")
    
    # Gemini
    print(f"\nGemini CLI (ENABLE_GEMINI_CLI={settings.ENABLE_GEMINI_CLI}):")
    if settings.ENABLE_GEMINI_CLI:
        check_config("GOOGLE_API_KEY", settings.GOOGLE_API_KEY, True)
        if not gemini_installed:
            print("  ⚠ Warning: Gemini CLI is enabled but not installed!")
    
    print(f"\nCLI Tool Timeout: {settings.CLI_TOOL_TIMEOUT} seconds")
    
    # Summary
    print()
    print("=" * 60)
    print("Summary:")
    print("-" * 60)
    
    any_enabled = (settings.ENABLE_CODEX_CLI or 
                   settings.ENABLE_CLAUDE_CODE or 
                   settings.ENABLE_GEMINI_CLI)
    
    if not any_enabled:
        print("ℹ No CLI coding assistants are currently enabled.")
        print("  To enable, set ENABLE_CODEX_CLI=True (or similar) in .env")
    else:
        enabled_tools = []
        if settings.ENABLE_CODEX_CLI:
            enabled_tools.append("Codex CLI")
        if settings.ENABLE_CLAUDE_CODE:
            enabled_tools.append("Claude Code")
        if settings.ENABLE_GEMINI_CLI:
            enabled_tools.append("Gemini CLI")
        
        print(f"✓ Enabled tools: {', '.join(enabled_tools)}")
        
        # Check for issues
        issues = []
        if settings.ENABLE_CODEX_CLI and not codex_installed:
            issues.append("Codex CLI not installed")
        if settings.ENABLE_CLAUDE_CODE and not claude_installed:
            issues.append("Claude Code not installed")
        if settings.ENABLE_GEMINI_CLI and not gemini_installed:
            issues.append("Gemini CLI not installed")
        
        if settings.ENABLE_CODEX_CLI and not settings.OPENAI_API_KEY:
            issues.append("OPENAI_API_KEY not set")
        if settings.ENABLE_CLAUDE_CODE and not settings.ANTHROPIC_API_KEY:
            issues.append("ANTHROPIC_API_KEY not set")
        # Gemini can work without API key if authenticated via Google account
        
        if issues:
            print(f"\n⚠ Issues found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("\n✓ All enabled tools are properly configured!")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
