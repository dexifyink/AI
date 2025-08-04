"""
Main chatbot class that integrates all components for DEXIFY AI.
"""

import os
import sys
import time
import json
from typing import Dict, Any, List, Optional, Union, Tuple
from pathlib import Path
import datetime

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from config.config import SYSTEM_PROMPT, MODEL_NAME
from models.ollama_model import OllamaModel
from utils.logger import setup_logger
from utils.file_operations import read_file, write_file, list_files
from utils.web_search import search_web, extract_webpage_content
from utils.system_commands import execute_command
from utils.task_manager import TaskManager
from config.system_prompts import SYSTEM_PROMPTS

# Set up logger
logger = setup_logger("chatbot")

class Chatbot:
    """
    Main chatbot class that integrates all components.
    """
    
    def __init__(
        self,
        model_name: str = MODEL_NAME,
        system_prompt: str = SYSTEM_PROMPT,
        todo_file_path: str = "todo.md",
        user_settings_path: str = "user_settings.json"
    ):
        """
        Initialize the chatbot.
        
        Args:
            model_name (str, optional): Name of the model. Defaults to MODEL_NAME.
            system_prompt (str, optional): System prompt. Defaults to SYSTEM_PROMPT.
            todo_file_path (str, optional): Path to the todo.md file. Defaults to "todo.md".
            user_settings_path (str, optional): Path to user settings file. Defaults to "user_settings.json".
        """
        self.user_settings_path = user_settings_path
        self.settings = self.load_user_settings()
        
        # Use settings if available, otherwise use defaults
        model_name = self.settings.get("model_name", model_name)
        system_prompt = self.settings.get("system_prompt", system_prompt)
        
        self.model = OllamaModel(model_name=model_name, system_prompt=system_prompt)
        self.task_manager = TaskManager(todo_file_path=todo_file_path)
        
        # Set model parameters from settings if available
        if "temperature" in self.settings:
            self.model.temperature = self.settings["temperature"]
        if "top_p" in self.settings:
            self.model.top_p = self.settings["top_p"]
        if "max_tokens" in self.settings:
            self.model.max_tokens = self.settings["max_tokens"]
        
        # Initialize projects directory
        self.projects_dir = "projects"
        os.makedirs(self.projects_dir, exist_ok=True)
        
        # Check if model exists, if not pull it
        if not self.model.check_model_exists():
            logger.info(f"Model {model_name} not found, pulling...")
            self.model.pull_model()
    
    def load_user_settings(self) -> Dict[str, Any]:
        """
        Load user settings from file.
        
        Returns:
            Dict[str, Any]: User settings.
        """
        try:
            if os.path.exists(self.user_settings_path):
                with open(self.user_settings_path, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Error loading user settings: {e}")
            return {}
    
    def save_user_settings(self) -> bool:
        """
        Save user settings to file.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            # Update settings with current model parameters
            self.settings.update({
                "model_name": self.model.model_name,
                "system_prompt": self.model.system_prompt,
                "temperature": self.model.temperature,
                "top_p": self.model.top_p,
                "max_tokens": self.model.max_tokens,
                "last_updated": datetime.datetime.now().isoformat()
            })
            
            with open(self.user_settings_path, 'w') as f:
                json.dump(self.settings, f, indent=4)
            
            logger.info("User settings saved successfully")
            return True
        except Exception as e:
            logger.error(f"Error saving user settings: {e}")
            return False
    
    def chat(self, message: str, stream: bool = False) -> str:
        """
        Chat with the model.
        
        Args:
            message (str): User message.
            stream (bool, optional): Whether to stream the response. Defaults to False.
            
        Returns:
            str: Model response.
        """
        # Process the message to detect commands
        if message.startswith("/"):
            return self.process_command(message)
        
        # Generate response
        if stream:
            return self.model.generate_stream(message)
        else:
            return self.model.generate(message)
    
    def process_command(self, command: str) -> str:
        """
        Process a command.
        
        Args:
            command (str): Command to process.
            
        Returns:
            str: Command result.
        """
        parts = command.split()
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        if cmd == "/reset":
            self.model.reset_conversation()
            return "Conversation reset."
        
        elif cmd == "/system":
            if not args:
                return f"Current system prompt: {self.model.system_prompt}"
            
            # Check if the argument is a predefined system prompt
            if args[0].lower() in SYSTEM_PROMPTS:
                prompt_key = args[0].lower()
                self.model.set_system_prompt(SYSTEM_PROMPTS[prompt_key])
                self.save_user_settings()
                return f"System prompt set to predefined template: {prompt_key}"
            else:
                new_prompt = " ".join(args)
                self.model.set_system_prompt(new_prompt)
                self.save_user_settings()
                return f"System prompt updated to: {new_prompt}"
        
        elif cmd == "/search":
            if not args:
                return "Please provide a search query."
            
            query = " ".join(args)
            results = search_web(query)
            
            if not results:
                return "No search results found."
            
            response = f"Search results for '{query}':\n\n"
            for i, result in enumerate(results[:5], 1):
                response += f"{i}. {result['title']}\n   {result['url']}\n   {result['snippet']}\n\n"
            
            return response
        
        elif cmd == "/extract":
            if not args:
                return "Please provide a URL to extract content from."
            
            url = args[0]
            content = extract_webpage_content(url)
            
            if not content or content.startswith("[Error"):
                return f"Failed to extract content from {url}."
            
            # Truncate content if too long
            if len(content) > 1000:
                content = content[:997] + "..."
            
            return f"Content extracted from {url}:\n\n{content}"
        
        elif cmd == "/execute":
            if not args:
                return "Please provide a command to execute."
            
            cmd_to_execute = " ".join(args)
            result = execute_command(cmd_to_execute)
            
            response = f"Command: {cmd_to_execute}\n"
            response += f"Exit code: {result['exit_code']}\n\n"
            
            if result['output']:
                response += f"Output:\n{result['output']}\n\n"
            
            if result['error']:
                response += f"Error:\n{result['error']}"
            
            return response
        
        elif cmd == "/task":
            if not args:
                return "Please provide a task subcommand (add, complete, list, etc.)."
            
            task_cmd = args[0].lower()
            task_args = args[1:] if len(args) > 1 else []
            
            if task_cmd == "add":
                if not task_args:
                    return "Please provide a task description."
                
                task_text = " ".join(task_args)
                section = "Tasks"  # Default section
                
                # Check if section is specified
                if ":" in task_text:
                    parts = task_text.split(":", 1)
                    if len(parts) == 2:
                        section = parts[0].strip()
                        task_text = parts[1].strip()
                
                success = self.task_manager.add_task(task_text, section)
                
                if success:
                    return f"Task '{task_text}' added to section '{section}'."
                else:
                    return f"Failed to add task '{task_text}'."
            
            elif task_cmd == "complete":
                if not task_args:
                    return "Please provide a task description."
                
                task_text = " ".join(task_args)
                success = self.task_manager.complete_task(task_text)
                
                if success:
                    return f"Task '{task_text}' marked as completed."
                else:
                    return f"Failed to mark task '{task_text}' as completed."
            
            elif task_cmd == "list":
                sections = self.task_manager.parse_todo_file()
                
                if not sections:
                    return "No tasks found."
                
                response = "Tasks:\n\n"
                
                for section, tasks in sections.items():
                    if tasks:
                        response += f"## {section}\n"
                        
                        for task in tasks:
                            status = "✅" if task["completed"] else "❌"
                            response += f"{status} {task['text']}\n"
                        
                        response += "\n"
                
                return response
            
            elif task_cmd == "progress":
                report = self.task_manager.generate_progress_report()
                return report
            
            else:
                return f"Unknown task subcommand: {task_cmd}"
        
        elif cmd == "/settings":
            if not args:
                # Display current settings
                settings_info = "Current Settings:\n\n"
                settings_info += f"Model: {self.model.model_name}\n"
                settings_info += f"Temperature: {self.model.temperature}\n"
                settings_info += f"Top P: {self.model.top_p}\n"
                settings_info += f"Max Tokens: {self.model.max_tokens}\n"
                return settings_info
            
            setting_name = args[0].lower()
            
            if len(args) == 1:
                # Get specific setting
                if setting_name == "model":
                    return f"Current model: {self.model.model_name}"
                elif setting_name == "temperature":
                    return f"Current temperature: {self.model.temperature}"
                elif setting_name == "top_p":
                    return f"Current top_p: {self.model.top_p}"
                elif setting_name == "max_tokens":
                    return f"Current max_tokens: {self.model.max_tokens}"
                else:
                    return f"Unknown setting: {setting_name}"
            
            # Set specific setting
            if len(args) >= 2:
                setting_value = args[1]
                
                if setting_name == "model":
                    self.model.model_name = setting_value
                    self.save_user_settings()
                    return f"Model set to: {setting_value}"
                elif setting_name == "temperature":
                    try:
                        temp_value = float(setting_value)
                        self.model.temperature = temp_value
                        self.save_user_settings()
                        return f"Temperature set to: {temp_value}"
                    except ValueError:
                        return f"Invalid temperature value: {setting_value}"
                elif setting_name == "top_p":
                    try:
                        top_p_value = float(setting_value)
                        self.model.top_p = top_p_value
                        self.save_user_settings()
                        return f"Top P set to: {top_p_value}"
                    except ValueError:
                        return f"Invalid top_p value: {setting_value}"
                elif setting_name == "max_tokens":
                    try:
                        max_tokens_value = int(setting_value)
                        self.model.max_tokens = max_tokens_value
                        self.save_user_settings()
                        return f"Max tokens set to: {max_tokens_value}"
                    except ValueError:
                        return f"Invalid max_tokens value: {setting_value}"
                else:
                    return f"Unknown setting: {setting_name}"
        
        elif cmd == "/project":
            if not args:
                return "Please provide a project subcommand (create, list, open, etc.)."
            
            project_cmd = args[0].lower()
            project_args = args[1:] if len(args) > 1 else []
            
            if project_cmd == "create":
                if not project_args:
                    return "Please provide a project name."
                
                project_name = project_args[0]
                project_dir = os.path.join(self.projects_dir, project_name)
                
                if os.path.exists(project_dir):
                    return f"Project '{project_name}' already exists."
                
                try:
                    os.makedirs(project_dir)
                    
                    # Create project metadata
                    metadata = {
                        "name": project_name,
                        "created": datetime.datetime.now().isoformat(),
                        "description": " ".join(project_args[1:]) if len(project_args) > 1 else "",
                        "type": "general"
                    }
                    
                    with open(os.path.join(project_dir, "metadata.json"), 'w') as f:
                        json.dump(metadata, f, indent=4)
                    
                    # Create project README
                    readme_content = f"# {project_name}\n\n"
                    readme_content += f"Created: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    readme_content += f"Description: {metadata['description']}\n\n"
                    readme_content += "## Overview\n\n"
                    readme_content += "This project was created with DEXIFY AI.\n\n"
                    
                    with open(os.path.join(project_dir, "README.md"), 'w') as f:
                        f.write(readme_content)
                    
                    return f"Project '{project_name}' created successfully."
                
                except Exception as e:
                    logger.error(f"Error creating project: {e}")
                    return f"Error creating project: {str(e)}"
            
            elif project_cmd == "list":
                try:
                    projects = []
                    
                    for project_name in os.listdir(self.projects_dir):
                        project_dir = os.path.join(self.projects_dir, project_name)
                        
                        if os.path.isdir(project_dir):
                            metadata_path = os.path.join(project_dir, "metadata.json")
                            
                            if os.path.exists(metadata_path):
                                with open(metadata_path, 'r') as f:
                                    metadata = json.load(f)
                                
                                projects.append({
                                    "name": metadata.get("name", project_name),
                                    "created": metadata.get("created", "Unknown"),
                                    "description": metadata.get("description", ""),
                                    "type": metadata.get("type", "general")
                                })
                            else:
                                projects.append({
                                    "name": project_name,
                                    "created": "Unknown",
                                    "description": "",
                                    "type": "general"
                                })
                    
                    if not projects:
                        return "No projects found."
                    
                    response = "Projects:\n\n"
                    
                    for project in projects:
                        response += f"- {project['name']}\n"
                        response += f"  Created: {project['created']}\n"
                        response += f"  Type: {project['type']}\n"
                        
                        if project['description']:
                            response += f"  Description: {project['description']}\n"
                        
                        response += "\n"
                    
                    return response
                
                except Exception as e:
                    logger.error(f"Error listing projects: {e}")
                    return f"Error listing projects: {str(e)}"
            
            elif project_cmd == "open":
                if not project_args:
                    return "Please provide a project name."
                
                project_name = project_args[0]
                project_dir = os.path.join(self.projects_dir, project_name)
                
                if not os.path.exists(project_dir):
                    return f"Project '{project_name}' not found."
                
                try:
                    # Read project metadata
                    metadata_path = os.path.join(project_dir, "metadata.json")
                    
                    if os.path.exists(metadata_path):
                        with open(metadata_path, 'r') as f:
                            metadata = json.load(f)
                    else:
                        metadata = {
                            "name": project_name,
                            "created": "Unknown",
                            "description": "",
                            "type": "general"
                        }
                    
                    # Read project README
                    readme_path = os.path.join(project_dir, "README.md")
                    
                    if os.path.exists(readme_path):
                        with open(readme_path, 'r') as f:
                            readme = f.read()
                    else:
                        readme = f"# {project_name}\n\nNo README found."
                    
                    # List project files
                    files = []
                    
                    for root, dirs, filenames in os.walk(project_dir):
                        for filename in filenames:
                            if filename not in ["metadata.json", "README.md"]:
                                rel_path = os.path.relpath(os.path.join(root, filename), project_dir)
                                files.append(rel_path)
                    
                    response = f"# Project: {metadata['name']}\n\n"
                    response += f"Created: {metadata['created']}\n"
                    response += f"Type: {metadata['type']}\n"
                    
                    if metadata['description']:
                        response += f"Description: {metadata['description']}\n"
                    
                    response += "\n## Files\n\n"
                    
                    if files:
                        for file in files:
                            response += f"- {file}\n"
                    else:
                        response += "No files found.\n"
                    
                    response += "\n## README\n\n"
                    response += readme
                    
                    return response
                
                except Exception as e:
                    logger.error(f"Error opening project: {e}")
                    return f"Error opening project: {str(e)}"
            
            else:
                return f"Unknown project subcommand: {project_cmd}"
        
        elif cmd == "/help":
            return self.get_help_text()
        
        elif cmd == "/version":
            return "DEXIFY AI v1.0.0\nPowered by Ollama with Deepseek-R1:14B"
        
        else:
            return f"Unknown command: {cmd}"
    
    def get_help_text(self) -> str:
        """
        Get help text for available commands.
        
        Returns:
            str: Help text.
        """
        help_text = "# DEXIFY AI Help\n\n"
        help_text += "## Available Commands\n\n"
        help_text += "/reset - Reset the conversation history\n"
        help_text += "/system [prompt] - Get or set the system prompt\n"
        help_text += "/search [query] - Search the web\n"
        help_text += "/extract [url] - Extract content from a webpage\n"
        help_text += "/execute [command] - Execute a system command\n"
        help_text += "/task add [task] - Add a task\n"
        help_text += "/task complete [task] - Mark a task as completed\n"
        help_text += "/task list - List all tasks\n"
        help_text += "/task progress - Generate a progress report\n"
        help_text += "/settings - View or change settings\n"
        help_text += "/project create [name] - Create a new project\n"
        help_text += "/project list - List all projects\n"
        help_text += "/project open [name] - Open a project\n"
        help_text += "/version - Show version information\n"
        help_text += "/help - Show this help text\n\n"
        
        help_text += "## System Prompt Templates\n\n"
        help_text += "Use /system [template_name] to set a predefined system prompt:\n\n"
        
        for name in SYSTEM_PROMPTS.keys():
            help_text += f"- {name}\n"
        
        help_text += "\nExample: /system superninja\n\n"
        
        help_text += "## Settings\n\n"
        help_text += "/settings - View all settings\n"
        help_text += "/settings model [name] - Set the model\n"
        help_text += "/settings temperature [value] - Set the temperature (0.0-2.0)\n"
        help_text += "/settings top_p [value] - Set the top_p (0.0-1.0)\n"
        help_text += "/settings max_tokens [value] - Set the max tokens\n\n"
        
        return help_text
    
    def detect_capabilities(self, message: str) -> Dict[str, bool]:
        """
        Detect required capabilities from a message.
        
        Args:
            message (str): User message.
            
        Returns:
            Dict[str, bool]: Dictionary of capabilities.
        """
        capabilities = {
            "file_operations": False,
            "web_search": False,
            "system_commands": False,
            "task_management": False,
            "project_management": False,
            "settings_management": False
        }
        
        # File operations
        file_keywords = ["file", "read", "write", "create", "delete", "open", "save", "document", "text"]
        if any(keyword in message.lower() for keyword in file_keywords):
            capabilities["file_operations"] = True
        
        # Web search
        web_keywords = ["search", "web", "internet", "find", "google", "look up", "research", "information"]
        if any(keyword in message.lower() for keyword in web_keywords):
            capabilities["web_search"] = True
        
        # System commands
        system_keywords = ["command", "execute", "run", "terminal", "shell", "bash", "cmd", "powershell", "script"]
        if any(keyword in message.lower() for keyword in system_keywords):
            capabilities["system_commands"] = True
        
        # Task management
        task_keywords = ["task", "todo", "to-do", "to do", "list", "plan", "schedule", "organize", "track"]
        if any(keyword in message.lower() for keyword in task_keywords):
            capabilities["task_management"] = True
        
        # Project management
        project_keywords = ["project", "create", "manage", "portfolio", "workspace"]
        if any(keyword in message.lower() for keyword in project_keywords):
            capabilities["project_management"] = True
        
        # Settings management
        settings_keywords = ["settings", "configure", "setup", "preference", "option", "parameter"]
        if any(keyword in message.lower() for keyword in settings_keywords):
            capabilities["settings_management"] = True
        
        return capabilities
    
    def run_interactive(self) -> None:
        """
        Run the chatbot in interactive mode.
        """
        print(f"DEXIFY AI initialized with model: {self.model.model_name}")
        print("Type '/help' for available commands or '/exit' to quit.")
        print()
        
        while True:
            try:
                user_input = input("You: ")
                
                if user_input.lower() == "/exit":
                    print("Thank you for using DEXIFY AI. Goodbye!")
                    break
                
                start_time = time.time()
                response = self.chat(user_input, stream=True)
                end_time = time.time()
                
                print(f"\nTime: {end_time - start_time:.2f}s")
                print()
            
            except KeyboardInterrupt:
                print("\nThank you for using DEXIFY AI. Goodbye!")
                break
            
            except Exception as e:
                logger.error(f"Error in interactive mode: {e}")
                print(f"Error: {str(e)}")