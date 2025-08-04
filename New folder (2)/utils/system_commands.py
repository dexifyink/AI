"""
Utility functions for system command execution.
"""

import os
import subprocess
import shlex
import platform
import psutil
from typing import Dict, Any, List, Tuple, Optional, Union
from pathlib import Path
import time
import signal
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("system_commands")

def execute_command(command: str, timeout: int = 60, cwd: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute a system command and return the result.
    
    Args:
        command (str): Command to execute.
        timeout (int, optional): Timeout in seconds. Defaults to 60.
        cwd (Optional[str], optional): Working directory. Defaults to None.
        
    Returns:
        Dict[str, Any]: Dictionary with output, exit code, and error.
    """
    try:
        # Split command into arguments if it's a string
        if isinstance(command, str):
            if platform.system() == "Windows":
                args = command  # On Windows, use the command as is
            else:
                args = shlex.split(command)  # On Unix, split the command
        else:
            args = command
        
        # Execute command
        process = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
            shell=isinstance(command, str)  # Use shell if command is a string
        )
        
        # Wait for the process to complete with timeout
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            exit_code = process.returncode
        except subprocess.TimeoutExpired:
            # Kill the process if it times out
            process.kill()
            stdout, stderr = process.communicate()
            exit_code = -1
            stderr += f"\nCommand timed out after {timeout} seconds."
        
        logger.info(f"Command executed: {command}, Exit code: {exit_code}")
        
        return {
            "output": stdout,
            "error": stderr,
            "exit_code": exit_code
        }
    
    except Exception as e:
        logger.error(f"Error executing command '{command}': {e}")
        return {
            "output": "",
            "error": str(e),
            "exit_code": -1
        }

def execute_command_async(command: str, cwd: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute a system command asynchronously and return the process ID.
    
    Args:
        command (str): Command to execute.
        cwd (Optional[str], optional): Working directory. Defaults to None.
        
    Returns:
        Dict[str, Any]: Dictionary with process ID and command.
    """
    try:
        # Split command into arguments if it's a string
        if isinstance(command, str):
            if platform.system() == "Windows":
                args = command  # On Windows, use the command as is
            else:
                args = shlex.split(command)  # On Unix, split the command
        else:
            args = command
        
        # Execute command asynchronously
        process = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
            shell=isinstance(command, str)  # Use shell if command is a string
        )
        
        logger.info(f"Command executed asynchronously: {command}, PID: {process.pid}")
        
        return {
            "pid": process.pid,
            "command": command
        }
    
    except Exception as e:
        logger.error(f"Error executing command asynchronously '{command}': {e}")
        return {
            "pid": -1,
            "command": command,
            "error": str(e)
        }

def kill_process(pid: int) -> bool:
    """
    Kill a process by its process ID.
    
    Args:
        pid (int): Process ID.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        if platform.system() == "Windows":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], check=True)
        else:
            os.kill(pid, signal.SIGTERM)
            
        logger.info(f"Process with PID {pid} killed successfully.")
        return True
    
    except Exception as e:
        logger.error(f"Error killing process with PID {pid}: {e}")
        return False

def get_process_info(pid: int) -> Dict[str, Any]:
    """
    Get information about a process.
    
    Args:
        pid (int): Process ID.
        
    Returns:
        Dict[str, Any]: Process information.
    """
    try:
        process = psutil.Process(pid)
        
        return {
            "pid": process.pid,
            "name": process.name(),
            "status": process.status(),
            "cpu_percent": process.cpu_percent(),
            "memory_percent": process.memory_percent(),
            "create_time": process.create_time(),
            "cmdline": process.cmdline()
        }
    
    except Exception as e:
        logger.error(f"Error getting process info for PID {pid}: {e}")
        return {
            "pid": pid,
            "error": str(e)
        }

def list_processes() -> List[Dict[str, Any]]:
    """
    List all running processes.
    
    Returns:
        List[Dict[str, Any]]: List of process information.
    """
    try:
        processes = []
        for process in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_percent', 'create_time']):
            processes.append(process.info)
        
        return processes
    
    except Exception as e:
        logger.error(f"Error listing processes: {e}")
        return []

def get_system_info() -> Dict[str, Any]:
    """
    Get system information.
    
    Returns:
        Dict[str, Any]: System information.
    """
    try:
        cpu_count = psutil.cpu_count()
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "cpu_count": cpu_count,
            "cpu_percent": cpu_percent,
            "memory_total": memory.total,
            "memory_available": memory.available,
            "memory_percent": memory.percent,
            "disk_total": disk.total,
            "disk_free": disk.free,
            "disk_percent": disk.percent
        }
    
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        return {
            "error": str(e)
        }

def create_tmux_session(session_name: str, command: str, cwd: Optional[str] = None) -> bool:
    """
    Create a tmux session and run a command.
    
    Args:
        session_name (str): Name of the tmux session.
        command (str): Command to run in the session.
        cwd (Optional[str], optional): Working directory. Defaults to None.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Check if tmux is installed
        which_result = execute_command("which tmux")
        if which_result["exit_code"] != 0:
            logger.error("tmux is not installed.")
            return False
        
        # Check if session already exists
        check_result = execute_command(f"tmux has-session -t {session_name} 2>/dev/null")
        if check_result["exit_code"] == 0:
            logger.warning(f"tmux session '{session_name}' already exists.")
            return False
        
        # Create tmux session
        if cwd:
            create_result = execute_command(f"tmux new-session -d -s {session_name} -c {cwd} '{command}'")
        else:
            create_result = execute_command(f"tmux new-session -d -s {session_name} '{command}'")
        
        if create_result["exit_code"] == 0:
            logger.info(f"tmux session '{session_name}' created successfully.")
            return True
        else:
            logger.error(f"Failed to create tmux session '{session_name}': {create_result['error']}")
            return False
    
    except Exception as e:
        logger.error(f"Error creating tmux session '{session_name}': {e}")
        return False

def kill_tmux_session(session_name: str) -> bool:
    """
    Kill a tmux session.
    
    Args:
        session_name (str): Name of the tmux session.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Check if tmux is installed
        which_result = execute_command("which tmux")
        if which_result["exit_code"] != 0:
            logger.error("tmux is not installed.")
            return False
        
        # Check if session exists
        check_result = execute_command(f"tmux has-session -t {session_name} 2>/dev/null")
        if check_result["exit_code"] != 0:
            logger.warning(f"tmux session '{session_name}' does not exist.")
            return False
        
        # Kill tmux session
        kill_result = execute_command(f"tmux kill-session -t {session_name}")
        
        if kill_result["exit_code"] == 0:
            logger.info(f"tmux session '{session_name}' killed successfully.")
            return True
        else:
            logger.error(f"Failed to kill tmux session '{session_name}': {kill_result['error']}")
            return False
    
    except Exception as e:
        logger.error(f"Error killing tmux session '{session_name}': {e}")
        return False

def get_tmux_session_output(session_name: str) -> str:
    """
    Get the output of a tmux session.
    
    Args:
        session_name (str): Name of the tmux session.
        
    Returns:
        str: Output of the tmux session.
    """
    try:
        # Check if tmux is installed
        which_result = execute_command("which tmux")
        if which_result["exit_code"] != 0:
            logger.error("tmux is not installed.")
            return "Error: tmux is not installed."
        
        # Check if session exists
        check_result = execute_command(f"tmux has-session -t {session_name} 2>/dev/null")
        if check_result["exit_code"] != 0:
            logger.warning(f"tmux session '{session_name}' does not exist.")
            return f"Error: tmux session '{session_name}' does not exist."
        
        # Get tmux session output
        output_result = execute_command(f"tmux capture-pane -p -t {session_name}")
        
        if output_result["exit_code"] == 0:
            return output_result["output"]
        else:
            logger.error(f"Failed to get tmux session output for '{session_name}': {output_result['error']}")
            return f"Error: Failed to get tmux session output for '{session_name}'."
    
    except Exception as e:
        logger.error(f"Error getting tmux session output for '{session_name}': {e}")
        return f"Error: {str(e)}"

def list_tmux_sessions() -> List[str]:
    """
    List all tmux sessions.
    
    Returns:
        List[str]: List of tmux session names.
    """
    try:
        # Check if tmux is installed
        which_result = execute_command("which tmux")
        if which_result["exit_code"] != 0:
            logger.error("tmux is not installed.")
            return []
        
        # List tmux sessions
        list_result = execute_command("tmux list-sessions -F '#{session_name}'")
        
        if list_result["exit_code"] == 0:
            sessions = list_result["output"].strip().split('\n')
            return [session for session in sessions if session]  # Filter out empty strings
        else:
            logger.error(f"Failed to list tmux sessions: {list_result['error']}")
            return []
    
    except Exception as e:
        logger.error(f"Error listing tmux sessions: {e}")
        return []

def send_command_to_tmux_session(session_name: str, command: str) -> bool:
    """
    Send a command to a tmux session.
    
    Args:
        session_name (str): Name of the tmux session.
        command (str): Command to send.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Check if tmux is installed
        which_result = execute_command("which tmux")
        if which_result["exit_code"] != 0:
            logger.error("tmux is not installed.")
            return False
        
        # Check if session exists
        check_result = execute_command(f"tmux has-session -t {session_name} 2>/dev/null")
        if check_result["exit_code"] != 0:
            logger.warning(f"tmux session '{session_name}' does not exist.")
            return False
        
        # Send command to tmux session
        send_result = execute_command(f"tmux send-keys -t {session_name} '{command}' Enter")
        
        if send_result["exit_code"] == 0:
            logger.info(f"Command sent to tmux session '{session_name}' successfully.")
            return True
        else:
            logger.error(f"Failed to send command to tmux session '{session_name}': {send_result['error']}")
            return False
    
    except Exception as e:
        logger.error(f"Error sending command to tmux session '{session_name}': {e}")
        return False