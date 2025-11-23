#!/usr/bin/env python3
"""
MAOSM Launcher

Unified launcher for MAOSM server and dashboard.
Starts both FastAPI backend and Next.js frontend with a single command.
"""

import argparse
import os
import platform
import signal
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


class Colors:
    """ANSI color codes."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


class ProcessManager:
    """Manages server and dashboard processes."""
    
    def __init__(self, open_browser=True):
        self.server_process = None
        self.dashboard_process = None
        self.open_browser = open_browser
        self.is_windows = platform.system() == "Windows"
        
    def start_server(self):
        """Start the FastAPI server."""
        print(f"{Colors.OKBLUE}▶ Starting FastAPI server...{Colors.ENDC}")
        
        try:
            cmd = ["uv", "run", "uvicorn", "maosm.orchestrator.main:app",
                   "--host", "127.0.0.1", "--port", "8000"]
            
            if self.is_windows:
                # On Windows, CREATE_NEW_PROCESS_GROUP allows us to send CTRL_C
                self.server_process = subprocess.Popen(
                    cmd,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if self.is_windows else 0
                )
            else:
                self.server_process = subprocess.Popen(cmd)
            
            # Wait a bit to see if it crashes immediately
            time.sleep(2)
            
            if self.server_process.poll() is not None:
                print(f"{Colors.FAIL}✗ Server failed to start{Colors.ENDC}")
                return False
            
            print(f"{Colors.OKGREEN}✓ Server started (PID: {self.server_process.pid}){Colors.ENDC}")
            print(f"   API: http://localhost:8000")
            return True
            
        except Exception as e:
            print(f"{Colors.FAIL}✗ Failed to start server: {e}{Colors.ENDC}")
            return False
    
    def start_dashboard(self):
        """Start the Next.js dashboard."""
        print(f"\n{Colors.OKBLUE}▶ Starting Next.js dashboard...{Colors.ENDC}")
        
        dashboard_path = Path("maosm/dashboard")
        if not dashboard_path.exists():
            print(f"{Colors.FAIL}✗ Dashboard directory not found{Colors.ENDC}")
            return False
        
        try:
            cmd = ["npm", "run", "dev"]
            
            if self.is_windows:
                self.dashboard_process = subprocess.Popen(
                    cmd,
                    cwd=dashboard_path,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if self.is_windows else 0
                )
            else:
                self.dashboard_process = subprocess.Popen(cmd, cwd=dashboard_path)
            
            # Wait for dashboard to start
            print(f"   Waiting for dashboard to start...")
            time.sleep(5)
            
            if self.dashboard_process.poll() is not None:
                print(f"{Colors.FAIL}✗ Dashboard failed to start{Colors.ENDC}")
                return False
            
            print(f"{Colors.OKGREEN}✓ Dashboard started (PID: {self.dashboard_process.pid}){Colors.ENDC}")
            print(f"   UI: http://localhost:3000")
            
            # Open browser if requested
            if self.open_browser:
                time.sleep(2)
                print(f"\n{Colors.OKCYAN}Opening browser...{Colors.ENDC}")
                webbrowser.open("http://localhost:3000")
            
            return True
            
        except Exception as e:
            print(f"{Colors.FAIL}✗ Failed to start dashboard: {e}{Colors.ENDC}")
            return False
    
    def stop_all(self):
        """Stop all processes gracefully."""
        print(f"\n{Colors.WARNING}Shutting down...{Colors.ENDC}")
        
        # Stop dashboard
        if self.dashboard_process and self.dashboard_process.poll() is None:
            print(f"  Stopping dashboard (PID: {self.dashboard_process.pid})...")
            try:
                if self.is_windows:
                    # On Windows, use taskkill to terminate the process tree
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(self.dashboard_process.pid)],
                        capture_output=True
                    )
                else:
                    self.dashboard_process.terminate()
                    self.dashboard_process.wait(timeout=5)
            except Exception as e:
                print(f"    Warning: {e}")
        
        # Stop server
        if self.server_process and self.server_process.poll() is None:
            print(f"  Stopping server (PID: {self.server_process.pid})...")
            try:
                if self.is_windows:
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(self.server_process.pid)],
                        capture_output=True
                    )
                else:
                    self.server_process.terminate()
                    self.server_process.wait(timeout=5)
            except Exception as e:
                print(f"    Warning: {e}")
        
        print(f"{Colors.OKGREEN}Shutdown complete{Colors.ENDC}")
    
    def monitor_processes(self):
        """Monitor processes and restart if they crash."""
        print(f"\n{Colors.OKGREEN}{Colors.BOLD}MAOSM is running!{Colors.ENDC}")
        print(f"{Colors.OKCYAN}Press CTRL+C to stop{Colors.ENDC}\n")
        
        try:
            while True:
                time.sleep(2)
                
                # Check server
                if self.server_process and self.server_process.poll() is not None:
                    print(f"{Colors.FAIL}✗ Server crashed! Exit code: {self.server_process.returncode}{Colors.ENDC}")
                    print(f"{Colors.WARNING}Attempting to restart...{Colors.ENDC}")
                    self.start_server()
                
                # Check dashboard
                if self.dashboard_process and self.dashboard_process.poll() is not None:
                    print(f"{Colors.FAIL}✗ Dashboard crashed! Exit code: {self.dashboard_process.returncode}{Colors.ENDC}")
                    print(f"{Colors.WARNING}Attempting to restart...{Colors.ENDC}")
                    self.start_dashboard()
                    
        except KeyboardInterrupt:
            pass


def print_header():
    """Print application header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}")
    print("╔═══════════════════════════════════════════════════════╗")
    print("║                                                       ║")
    print("║      MAOSM (Multi-Agent Orchestrator with SM)        ║")
    print("║                                                       ║")
    print("╚═══════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}\n")


def check_env_file():
    """Check if .env file exists."""
    if not Path(".env").exists():
        print(f"{Colors.WARNING}⚠ .env file not found{Colors.ENDC}")
        print(f"   Please run: python install.py")
        return False
    return True


def main():
    """Main launcher function."""
    parser = argparse.ArgumentParser(description="MAOSM Unified Launcher")
    parser.add_argument("--server", action="store_true", help="Start server only")
    parser.add_argument("--dashboard", action="store_true", help="Start dashboard only")
    parser.add_argument("--no-browser", action="store_true", help="Don't open browser automatically")
    args = parser.parse_args()
    
    print_header()
    
    # Check environment
    if not check_env_file():
        sys.exit(1)
    
    # Determine what to start
    start_server = not args.dashboard or args.server
    start_dashboard = not args.server or args.dashboard
    
    # Create process manager
    manager = ProcessManager(open_browser=not args.no_browser and start_dashboard)
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        manager.stop_all()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, signal_handler)
    
    # Start processes
    success = True
    
    if start_server:
        success = manager.start_server() and success
    
    if start_dashboard:
        success = manager.start_dashboard() and success
    
    if not success:
        print(f"\n{Colors.FAIL}Failed to start some components{Colors.ENDC}")
        manager.stop_all()
        sys.exit(1)
    
    # Monitor processes
    manager.monitor_processes()
    manager.stop_all()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n{Colors.FAIL}Unexpected error: {e}{Colors.ENDC}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
