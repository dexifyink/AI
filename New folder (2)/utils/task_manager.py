"""
Utility for managing tasks and maintaining a todo.md file.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from utils.logger import setup_logger
from utils.file_operations import read_file, write_file, append_to_file

# Set up logger
logger = setup_logger("task_manager")

class TaskManager:
    """
    Class for managing tasks and maintaining a todo.md file.
    """
    
    def __init__(self, todo_file_path: str = "todo.md"):
        """
        Initialize the TaskManager.
        
        Args:
            todo_file_path (str, optional): Path to the todo.md file. Defaults to "todo.md".
        """
        self.todo_file_path = todo_file_path
        self.ensure_todo_file_exists()
    
    def ensure_todo_file_exists(self) -> None:
        """
        Ensure that the todo.md file exists.
        """
        if not os.path.exists(self.todo_file_path):
            self.create_todo_file()
    
    def create_todo_file(self) -> None:
        """
        Create a new todo.md file with a basic structure.
        """
        content = "# Todo List\n\n## Tasks\n- [ ] Initial task\n"
        write_file(self.todo_file_path, content)
        logger.info(f"Created new todo file at {self.todo_file_path}")
    
    def read_todo_file(self) -> str:
        """
        Read the contents of the todo.md file.
        
        Returns:
            str: Contents of the todo.md file.
        """
        return read_file(self.todo_file_path)
    
    def write_todo_file(self, content: str) -> bool:
        """
        Write content to the todo.md file.
        
        Args:
            content (str): Content to write.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        return write_file(self.todo_file_path, content)
    
    def parse_todo_file(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Parse the todo.md file into sections and tasks.
        
        Returns:
            Dict[str, List[Dict[str, Any]]]: Dictionary with sections and tasks.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        sections = {}
        current_section = "Uncategorized"
        sections[current_section] = []
        
        for line in lines:
            # Check if line is a section header
            if line.startswith('## '):
                current_section = line[3:].strip()
                sections[current_section] = []
            
            # Check if line is a task
            elif line.strip().startswith('- [ ]') or line.strip().startswith('- [x]'):
                is_completed = line.strip().startswith('- [x]')
                task_text = line.strip()[6:].strip()
                
                sections[current_section].append({
                    "text": task_text,
                    "completed": is_completed
                })
        
        return sections
    
    def get_all_tasks(self) -> List[Dict[str, Any]]:
        """
        Get all tasks from the todo.md file.
        
        Returns:
            List[Dict[str, Any]]: List of all tasks.
        """
        sections = self.parse_todo_file()
        all_tasks = []
        
        for section, tasks in sections.items():
            for task in tasks:
                all_tasks.append({
                    "section": section,
                    "text": task["text"],
                    "completed": task["completed"]
                })
        
        return all_tasks
    
    def get_incomplete_tasks(self) -> List[Dict[str, Any]]:
        """
        Get all incomplete tasks from the todo.md file.
        
        Returns:
            List[Dict[str, Any]]: List of incomplete tasks.
        """
        all_tasks = self.get_all_tasks()
        return [task for task in all_tasks if not task["completed"]]
    
    def get_completed_tasks(self) -> List[Dict[str, Any]]:
        """
        Get all completed tasks from the todo.md file.
        
        Returns:
            List[Dict[str, Any]]: List of completed tasks.
        """
        all_tasks = self.get_all_tasks()
        return [task for task in all_tasks if task["completed"]]
    
    def add_task(self, task_text: str, section: str = "Tasks") -> bool:
        """
        Add a new task to the todo.md file.
        
        Args:
            task_text (str): Text of the task.
            section (str, optional): Section to add the task to. Defaults to "Tasks".
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the section
        section_found = False
        section_index = -1
        
        for i, line in enumerate(lines):
            if line.startswith(f'## {section}'):
                section_found = True
                section_index = i
                break
        
        # If section not found, add it
        if not section_found:
            lines.append(f'\n## {section}')
            section_index = len(lines) - 1
        
        # Find the end of the section
        next_section_index = len(lines)
        for i in range(section_index + 1, len(lines)):
            if lines[i].startswith('## '):
                next_section_index = i
                break
        
        # Add the task at the end of the section
        lines.insert(next_section_index, f'- [ ] {task_text}')
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Added task '{task_text}' to section '{section}'")
        else:
            logger.error(f"Failed to add task '{task_text}' to section '{section}'")
        
        return result
    
    def complete_task(self, task_text: str, section: Optional[str] = None) -> bool:
        """
        Mark a task as completed.
        
        Args:
            task_text (str): Text of the task.
            section (Optional[str], optional): Section of the task. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the task
        task_found = False
        task_index = -1
        
        for i, line in enumerate(lines):
            if '- [ ]' in line and task_text in line:
                # If section is specified, check if the task is in the correct section
                if section:
                    # Find the section of this task
                    section_index = -1
                    for j in range(i, -1, -1):
                        if lines[j].startswith('## '):
                            section_index = j
                            break
                    
                    if section_index != -1 and lines[section_index][3:].strip() != section:
                        continue
                
                task_found = True
                task_index = i
                break
        
        if not task_found:
            logger.warning(f"Task '{task_text}' not found")
            return False
        
        # Mark the task as completed
        lines[task_index] = lines[task_index].replace('- [ ]', '- [x]')
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Marked task '{task_text}' as completed")
        else:
            logger.error(f"Failed to mark task '{task_text}' as completed")
        
        return result
    
    def uncomplete_task(self, task_text: str, section: Optional[str] = None) -> bool:
        """
        Mark a task as incomplete.
        
        Args:
            task_text (str): Text of the task.
            section (Optional[str], optional): Section of the task. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the task
        task_found = False
        task_index = -1
        
        for i, line in enumerate(lines):
            if '- [x]' in line and task_text in line:
                # If section is specified, check if the task is in the correct section
                if section:
                    # Find the section of this task
                    section_index = -1
                    for j in range(i, -1, -1):
                        if lines[j].startswith('## '):
                            section_index = j
                            break
                    
                    if section_index != -1 and lines[section_index][3:].strip() != section:
                        continue
                
                task_found = True
                task_index = i
                break
        
        if not task_found:
            logger.warning(f"Completed task '{task_text}' not found")
            return False
        
        # Mark the task as incomplete
        lines[task_index] = lines[task_index].replace('- [x]', '- [ ]')
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Marked task '{task_text}' as incomplete")
        else:
            logger.error(f"Failed to mark task '{task_text}' as incomplete")
        
        return result
    
    def remove_task(self, task_text: str, section: Optional[str] = None) -> bool:
        """
        Remove a task from the todo.md file.
        
        Args:
            task_text (str): Text of the task.
            section (Optional[str], optional): Section of the task. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the task
        task_found = False
        task_index = -1
        
        for i, line in enumerate(lines):
            if ('- [ ]' in line or '- [x]' in line) and task_text in line:
                # If section is specified, check if the task is in the correct section
                if section:
                    # Find the section of this task
                    section_index = -1
                    for j in range(i, -1, -1):
                        if lines[j].startswith('## '):
                            section_index = j
                            break
                    
                    if section_index != -1 and lines[section_index][3:].strip() != section:
                        continue
                
                task_found = True
                task_index = i
                break
        
        if not task_found:
            logger.warning(f"Task '{task_text}' not found")
            return False
        
        # Remove the task
        lines.pop(task_index)
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Removed task '{task_text}'")
        else:
            logger.error(f"Failed to remove task '{task_text}'")
        
        return result
    
    def add_section(self, section_name: str) -> bool:
        """
        Add a new section to the todo.md file.
        
        Args:
            section_name (str): Name of the section.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        
        # Check if section already exists
        if f'## {section_name}' in content:
            logger.warning(f"Section '{section_name}' already exists")
            return False
        
        # Add the section
        new_content = f"{content}\n\n## {section_name}"
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Added section '{section_name}'")
        else:
            logger.error(f"Failed to add section '{section_name}'")
        
        return result
    
    def remove_section(self, section_name: str) -> bool:
        """
        Remove a section and all its tasks from the todo.md file.
        
        Args:
            section_name (str): Name of the section.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the section
        section_found = False
        section_index = -1
        
        for i, line in enumerate(lines):
            if line == f'## {section_name}':
                section_found = True
                section_index = i
                break
        
        if not section_found:
            logger.warning(f"Section '{section_name}' not found")
            return False
        
        # Find the end of the section
        next_section_index = len(lines)
        for i in range(section_index + 1, len(lines)):
            if lines[i].startswith('## '):
                next_section_index = i
                break
        
        # Remove the section and its tasks
        lines = lines[:section_index] + lines[next_section_index:]
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Removed section '{section_name}'")
        else:
            logger.error(f"Failed to remove section '{section_name}'")
        
        return result
    
    def rename_section(self, old_name: str, new_name: str) -> bool:
        """
        Rename a section in the todo.md file.
        
        Args:
            old_name (str): Current name of the section.
            new_name (str): New name for the section.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        # Find the section
        section_found = False
        section_index = -1
        
        for i, line in enumerate(lines):
            if line == f'## {old_name}':
                section_found = True
                section_index = i
                break
        
        if not section_found:
            logger.warning(f"Section '{old_name}' not found")
            return False
        
        # Rename the section
        lines[section_index] = f'## {new_name}'
        
        # Write the updated content
        new_content = '\n'.join(lines)
        result = self.write_todo_file(new_content)
        
        if result:
            logger.info(f"Renamed section from '{old_name}' to '{new_name}'")
        else:
            logger.error(f"Failed to rename section from '{old_name}' to '{new_name}'")
        
        return result
    
    def get_sections(self) -> List[str]:
        """
        Get all sections from the todo.md file.
        
        Returns:
            List[str]: List of section names.
        """
        content = self.read_todo_file()
        lines = content.split('\n')
        
        sections = []
        for line in lines:
            if line.startswith('## '):
                sections.append(line[3:].strip())
        
        return sections
    
    def get_tasks_in_section(self, section_name: str) -> List[Dict[str, Any]]:
        """
        Get all tasks in a specific section.
        
        Args:
            section_name (str): Name of the section.
            
        Returns:
            List[Dict[str, Any]]: List of tasks in the section.
        """
        sections = self.parse_todo_file()
        
        if section_name not in sections:
            logger.warning(f"Section '{section_name}' not found")
            return []
        
        return sections[section_name]
    
    def is_task_completed(self, task_text: str, section: Optional[str] = None) -> bool:
        """
        Check if a task is completed.
        
        Args:
            task_text (str): Text of the task.
            section (Optional[str], optional): Section of the task. Defaults to None.
            
        Returns:
            bool: True if the task is completed, False otherwise.
        """
        all_tasks = self.get_all_tasks()
        
        for task in all_tasks:
            if task["text"] == task_text:
                if section is None or task["section"] == section:
                    return task["completed"]
        
        logger.warning(f"Task '{task_text}' not found")
        return False
    
    def are_all_tasks_completed(self) -> bool:
        """
        Check if all tasks are completed.
        
        Returns:
            bool: True if all tasks are completed, False otherwise.
        """
        incomplete_tasks = self.get_incomplete_tasks()
        return len(incomplete_tasks) == 0
    
    def create_todo_for_task(self, task_description: str) -> bool:
        """
        Create a new todo.md file for a specific task.
        
        Args:
            task_description (str): Description of the task.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content = f"# Todo List for {task_description}\n\n"
        content += f"Created: {timestamp}\n\n"
        content += "## Research & Setup\n"
        content += "- [ ] Research requirements\n"
        content += "- [ ] Set up environment\n\n"
        content += "## Implementation\n"
        content += "- [ ] Implement core functionality\n"
        content += "- [ ] Test implementation\n\n"
        content += "## Finalization\n"
        content += "- [ ] Review and refine\n"
        content += "- [ ] Document results\n"
        
        result = self.write_todo_file(content)
        
        if result:
            logger.info(f"Created new todo file for task: {task_description}")
        else:
            logger.error(f"Failed to create new todo file for task: {task_description}")
        
        return result
    
    def generate_progress_report(self) -> str:
        """
        Generate a progress report based on the todo.md file.
        
        Returns:
            str: Progress report.
        """
        all_tasks = self.get_all_tasks()
        completed_tasks = [task for task in all_tasks if task["completed"]]
        incomplete_tasks = [task for task in all_tasks if not task["completed"]]
        
        total_tasks = len(all_tasks)
        completed_count = len(completed_tasks)
        
        if total_tasks == 0:
            completion_percentage = 0
        else:
            completion_percentage = (completed_count / total_tasks) * 100
        
        report = "# Progress Report\n\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        report += f"## Summary\n"
        report += f"- Total Tasks: {total_tasks}\n"
        report += f"- Completed Tasks: {completed_count}\n"
        report += f"- Incomplete Tasks: {len(incomplete_tasks)}\n"
        report += f"- Completion Percentage: {completion_percentage:.2f}%\n\n"
        
        report += f"## Completed Tasks\n"
        for task in completed_tasks:
            report += f"- ✅ {task['text']} (Section: {task['section']})\n"
        
        report += f"\n## Incomplete Tasks\n"
        for task in incomplete_tasks:
            report += f"- ❌ {task['text']} (Section: {task['section']})\n"
        
        return report