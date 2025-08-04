"""
Web UI for the chatbot using Flask and Gradio.
"""

import os
import sys
import gradio as gr
from pathlib import Path
from threading import Thread
import time
import webbrowser
import json

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from chatbot import Chatbot
from config.config import MODEL_NAME, SYSTEM_PROMPT
from utils.logger import setup_logger
from config.system_prompts import SYSTEM_PROMPTS

# Set up logger
logger = setup_logger("web_ui")

# Custom CSS for the UI
CUSTOM_CSS = """
:root {
    --primary-color: #4a6baf;
    --secondary-color: #6c8eef;
    --accent-color: #3d5a9b;
    --background-color: #f5f7fa;
    --text-color: #333333;
    --border-color: #e0e5ec;
    --shadow-color: rgba(0, 0, 0, 0.1);
}

body {
    background-color: var(--background-color);
    color: var(--text-color);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.gradio-container {
    max-width: 1200px !important;
    margin: 0 auto;
}

.main-header {
    background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 20px;
    box-shadow: 0 4px 6px var(--shadow-color);
    text-align: center;
}

.main-header h1 {
    margin: 0;
    font-size: 2.5rem;
    font-weight: 700;
}

.main-header p {
    margin: 10px 0 0;
    font-size: 1.1rem;
    opacity: 0.9;
}

.tab-nav button {
    background-color: var(--primary-color) !important;
    color: white !important;
    border-radius: 5px !important;
    padding: 10px 15px !important;
    margin: 0 5px !important;
    transition: all 0.3s ease !important;
}

.tab-nav button:hover {
    background-color: var(--accent-color) !important;
    transform: translateY(-2px) !important;
}

.chatbot {
    height: 500px !important;
    border-radius: 10px !important;
    border: 1px solid var(--border-color) !important;
    box-shadow: 0 4px 6px var(--shadow-color) !important;
}

.message-bubble {
    border-radius: 15px !important;
    padding: 12px 18px !important;
    margin: 8px 0 !important;
}

.user-message {
    background-color: var(--primary-color) !important;
    color: white !important;
}

.bot-message {
    background-color: white !important;
    border: 1px solid var(--border-color) !important;
}

.input-area {
    border-radius: 10px !important;
    border: 1px solid var(--border-color) !important;
    padding: 10px !important;
}

.send-button {
    background-color: var(--primary-color) !important;
    color: white !important;
    border-radius: 5px !important;
    padding: 10px 20px !important;
    transition: all 0.3s ease !important;
}

.send-button:hover {
    background-color: var(--accent-color) !important;
    transform: translateY(-2px) !important;
}

.settings-card {
    background-color: white !important;
    border-radius: 10px !important;
    padding: 20px !important;
    box-shadow: 0 4px 6px var(--shadow-color) !important;
    margin-bottom: 20px !important;
}

.settings-title {
    font-size: 1.2rem !important;
    font-weight: 600 !important;
    margin-bottom: 15px !important;
    color: var(--primary-color) !important;
}

.preview-window {
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    box-shadow: 0 4px 6px var(--shadow-color) !important;
}

.preview-header {
    background-color: var(--primary-color) !important;
    color: white !important;
    padding: 10px 15px !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
}

.preview-title {
    font-weight: 600 !important;
    margin: 0 !important;
}

.preview-iframe {
    width: 100% !important;
    height: 500px !important;
    border: none !important;
}

.footer {
    text-align: center !important;
    margin-top: 30px !important;
    padding: 15px !important;
    font-size: 0.9rem !important;
    color: #666 !important;
}

/* Custom slider styling */
.gradio-slider input[type=range] {
    height: 8px !important;
    background: #e0e0e0 !important;
    border-radius: 4px !important;
}

.gradio-slider input[type=range]::-webkit-slider-thumb {
    background: var(--primary-color) !important;
}

/* Custom dropdown styling */
.gradio-dropdown select {
    border-radius: 5px !important;
    border: 1px solid var(--border-color) !important;
    padding: 8px 12px !important;
}
"""

def create_web_ui(chatbot_instance):
    """
    Create a Gradio web UI for the chatbot.
    
    Args:
        chatbot_instance (Chatbot): Chatbot instance.
        
    Returns:
        gr.Blocks: Gradio interface.
    """
    with gr.Blocks(title="DEXIFY AI", css=CUSTOM_CSS) as interface:
        # Header
        with gr.Row():
            gr.HTML("""
                <div class="main-header">
                    <h1>DEXIFY AI</h1>
                    <p>Powered by Ollama with Deepseek-R1:14B</p>
                </div>
            """)
        
        # Main interface with tabs
        with gr.Tabs() as tabs:
            # Chat Tab
            with gr.TabItem("Chat"):
                with gr.Row():
                    with gr.Column(scale=7):
                        chatbot_ui = gr.Chatbot(
                            label="Conversation",
                            height=600,
                            show_copy_button=True,
                            elem_classes="chatbot"
                        )
                        
                        with gr.Row():
                            message_input = gr.Textbox(
                                label="Message",
                                placeholder="Type a message or command (e.g., /help)...",
                                lines=3,
                                max_lines=10,
                                show_label=False,
                                elem_classes="input-area"
                            )
                            submit_button = gr.Button("Send", variant="primary", elem_classes="send-button")
                        
                        with gr.Row():
                            clear_button = gr.Button("Clear Conversation")
                            help_button = gr.Button("Help")
                    
                    # Preview Window (initially hidden)
                    with gr.Column(scale=3, visible=False) as preview_column:
                        gr.HTML("""
                            <div class="preview-header">
                                <div class="preview-title">Preview</div>
                                <div class="preview-controls">
                                    <button id="refresh-preview">🔄</button>
                                    <button id="close-preview">✖</button>
                                </div>
                            </div>
                        """)
                        preview_html = gr.HTML(
                            "<iframe class='preview-iframe' id='preview-frame' src='about:blank'></iframe>",
                            elem_classes="preview-window"
                        )
                
                # Preview Toggle Button
                preview_toggle = gr.Button("Toggle Preview Window")
            
            # Settings Tab
            with gr.TabItem("Settings"):
                with gr.Row():
                    with gr.Column():
                        with gr.Box(elem_classes="settings-card"):
                            gr.Markdown("### Model Settings", elem_classes="settings-title")
                            
                            model_dropdown = gr.Dropdown(
                                label="Model",
                                choices=[MODEL_NAME] + chatbot_instance.model.list_models(),
                                value=chatbot_instance.model.model_name
                            )
                            
                            system_prompt_dropdown = gr.Dropdown(
                                label="System Prompt Template",
                                choices=list(SYSTEM_PROMPTS.keys()),
                                value="default"
                            )
                            
                            system_prompt_input = gr.Textbox(
                                label="Custom System Prompt",
                                placeholder="Enter system prompt...",
                                lines=5,
                                max_lines=10,
                                value=chatbot_instance.model.system_prompt
                            )
                    
                    with gr.Column():
                        with gr.Box(elem_classes="settings-card"):
                            gr.Markdown("### Generation Settings", elem_classes="settings-title")
                            
                            temperature_slider = gr.Slider(
                                label="Temperature",
                                minimum=0.0,
                                maximum=2.0,
                                step=0.1,
                                value=chatbot_instance.model.temperature
                            )
                            
                            top_p_slider = gr.Slider(
                                label="Top P",
                                minimum=0.0,
                                maximum=1.0,
                                step=0.05,
                                value=chatbot_instance.model.top_p
                            )
                            
                            max_tokens_slider = gr.Slider(
                                label="Max Tokens",
                                minimum=100,
                                maximum=8192,
                                step=100,
                                value=chatbot_instance.model.max_tokens
                            )
                
                apply_settings_button = gr.Button("Apply Settings", variant="primary")
                settings_status = gr.Textbox(label="Status", interactive=False)
            
            # Task Management Tab
            with gr.TabItem("Task Management"):
                with gr.Row():
                    with gr.Column():
                        task_input = gr.Textbox(
                            label="Task",
                            placeholder="Enter task description...",
                            lines=2
                        )
                        
                        with gr.Row():
                            add_task_button = gr.Button("Add Task", variant="primary")
                            complete_task_button = gr.Button("Complete Task")
                        
                        list_tasks_button = gr.Button("List Tasks")
                        progress_button = gr.Button("Generate Progress Report")
                    
                    with gr.Column():
                        task_output = gr.Markdown(
                            label="Tasks",
                            value="Click 'List Tasks' to view current tasks."
                        )
            
            # Projects Tab
            with gr.TabItem("Projects"):
                with gr.Row():
                    with gr.Column():
                        project_name_input = gr.Textbox(
                            label="Project Name",
                            placeholder="Enter project name..."
                        )
                        
                        project_description_input = gr.Textbox(
                            label="Project Description",
                            placeholder="Enter project description...",
                            lines=3
                        )
                        
                        project_type_dropdown = gr.Dropdown(
                            label="Project Type",
                            choices=["Web Application", "Data Analysis", "Content Creation", "Other"]
                        )
                        
                        create_project_button = gr.Button("Create Project", variant="primary")
                    
                    with gr.Column():
                        projects_list = gr.Dataframe(
                            headers=["Name", "Type", "Created", "Status"],
                            datatype=["str", "str", "str", "str"],
                            row_count=5,
                            col_count=(4, "fixed"),
                            interactive=False
                        )
                        
                        load_projects_button = gr.Button("Load Projects")
                        open_project_button = gr.Button("Open Selected Project")
            
            # Help Tab
            with gr.TabItem("Help"):
                gr.Markdown("""
                # DEXIFY AI Help
                
                ## Available Commands
                
                - `/reset` - Reset the conversation history
                - `/system [prompt]` - Get or set the system prompt
                - `/search [query]` - Search the web
                - `/extract [url]` - Extract content from a webpage
                - `/execute [command]` - Execute a system command
                - `/task add [task]` - Add a task
                - `/task complete [task]` - Mark a task as completed
                - `/task list` - List all tasks
                - `/task progress` - Generate a progress report
                - `/help` - Show this help text
                
                ## Features
                
                - **Chat**: Interact with the DEXIFY AI powered by Ollama with Deepseek-R1:14B
                - **Settings**: Customize the model and generation parameters
                - **Task Management**: Track and manage tasks
                - **Projects**: Create and manage projects
                - **Preview Window**: View web content and project outputs
                
                ## Tips
                
                - Use the preview window to view web content and project outputs
                - Adjust the temperature for more creative or deterministic responses
                - Use system prompt templates for different use cases
                - Save your favorite prompts and settings for future use
                """)
        
        # Footer
        gr.HTML("""
            <div class="footer">
                <p>DEXIFY AI © 2025 | Powered by Ollama with Deepseek-R1:14B</p>
            </div>
        """)
        
        # Define functions for UI components
        def send_message(message, history):
            if not message:
                return history, ""
            
            # Add user message to history
            history = history + [(message, None)]
            
            # Get response from chatbot
            response = chatbot_instance.chat(message)
            
            # Update history with response
            history[-1] = (message, response)
            
            return history, ""
        
        def clear_conversation():
            chatbot_instance.model.reset_conversation()
            return [], ""
        
        def show_help():
            help_text = chatbot_instance.get_help_text()
            return [[None, help_text]]
        
        def toggle_preview():
            return gr.update(visible=not preview_column.visible)
        
        def update_system_prompt_from_template(template_name):
            if template_name in SYSTEM_PROMPTS:
                return SYSTEM_PROMPTS[template_name]
            return chatbot_instance.model.system_prompt
        
        def apply_settings(model, system_prompt, temperature, top_p, max_tokens):
            try:
                # Update model if changed
                if model != chatbot_instance.model.model_name:
                    chatbot_instance.model.model_name = model
                
                # Update system prompt if changed
                if system_prompt != chatbot_instance.model.system_prompt:
                    chatbot_instance.model.set_system_prompt(system_prompt)
                
                # Update model parameters
                chatbot_instance.model.set_model_parameters(
                    temperature=temperature,
                    top_p=top_p,
                    max_tokens=max_tokens
                )
                
                return "Settings applied successfully."
            except Exception as e:
                logger.error(f"Error applying settings: {e}")
                return f"Error applying settings: {str(e)}"
        
        def add_task(task):
            if not task:
                return "Please enter a task description."
            
            success = chatbot_instance.task_manager.add_task(task)
            
            if success:
                return f"Task '{task}' added successfully."
            else:
                return f"Failed to add task '{task}'."
        
        def complete_task(task):
            if not task:
                return "Please enter a task description."
            
            success = chatbot_instance.task_manager.complete_task(task)
            
            if success:
                return f"Task '{task}' marked as completed."
            else:
                return f"Failed to mark task '{task}' as completed."
        
        def list_tasks():
            sections = chatbot_instance.task_manager.parse_todo_file()
            
            if not sections:
                return "No tasks found."
            
            response = "# Tasks\n\n"
            
            for section, tasks in sections.items():
                if tasks:
                    response += f"## {section}\n"
                    
                    for task in tasks:
                        status = "✅" if task["completed"] else "❌"
                        response += f"{status} {task['text']}\n"
                    
                    response += "\n"
            
            return response
        
        def generate_progress_report():
            return chatbot_instance.task_manager.generate_progress_report()
        
        def load_projects():
            # This would normally load from a database or file
            # For now, we'll return some sample data
            sample_data = [
                ["Web Portfolio", "Web Application", "2025-08-03", "In Progress"],
                ["Data Analysis Dashboard", "Data Analysis", "2025-08-02", "Completed"],
                ["Blog Content Generator", "Content Creation", "2025-08-01", "Planned"]
            ]
            return sample_data
        
        def create_project(name, description, project_type):
            if not name:
                return "Please enter a project name."
            
            # This would normally save to a database or file
            # For now, we'll just return a success message
            return f"Project '{name}' created successfully."
        
        # Connect UI components to functions
        submit_button.click(
            send_message,
            inputs=[message_input, chatbot_ui],
            outputs=[chatbot_ui, message_input]
        )
        
        message_input.submit(
            send_message,
            inputs=[message_input, chatbot_ui],
            outputs=[chatbot_ui, message_input]
        )
        
        clear_button.click(
            clear_conversation,
            outputs=[chatbot_ui, message_input]
        )
        
        help_button.click(
            show_help,
            outputs=[chatbot_ui]
        )
        
        preview_toggle.click(
            toggle_preview,
            outputs=[preview_column]
        )
        
        system_prompt_dropdown.change(
            update_system_prompt_from_template,
            inputs=[system_prompt_dropdown],
            outputs=[system_prompt_input]
        )
        
        apply_settings_button.click(
            apply_settings,
            inputs=[model_dropdown, system_prompt_input, temperature_slider, top_p_slider, max_tokens_slider],
            outputs=[settings_status]
        )
        
        add_task_button.click(
            add_task,
            inputs=[task_input],
            outputs=[task_output]
        )
        
        complete_task_button.click(
            complete_task,
            inputs=[task_input],
            outputs=[task_output]
        )
        
        list_tasks_button.click(
            list_tasks,
            outputs=[task_output]
        )
        
        progress_button.click(
            generate_progress_report,
            outputs=[task_output]
        )
        
        load_projects_button.click(
            load_projects,
            outputs=[projects_list]
        )
        
        create_project_button.click(
            create_project,
            inputs=[project_name_input, project_description_input, project_type_dropdown],
            outputs=[task_output]
        )
    
    return interface

def start_web_ui(model_name=MODEL_NAME, system_prompt=SYSTEM_PROMPT, todo_file_path="todo.md", port=8000):
    """
    Start the web UI.
    
    Args:
        model_name (str, optional): Model name. Defaults to MODEL_NAME.
        system_prompt (str, optional): System prompt. Defaults to SYSTEM_PROMPT.
        todo_file_path (str, optional): Path to todo.md file. Defaults to "todo.md".
        port (int, optional): Port number. Defaults to 8000.
    """
    try:
        # Initialize chatbot
        chatbot_instance = Chatbot(
            model_name=model_name,
            system_prompt=system_prompt,
            todo_file_path=todo_file_path
        )
        
        # Create web UI
        interface = create_web_ui(chatbot_instance)
        
        # Launch web UI
        interface.launch(
            server_name="0.0.0.0",
            server_port=port,
            share=False,
            inbrowser=True
        )
    
    except Exception as e:
        logger.error(f"Error starting web UI: {e}")
        raise

if __name__ == "__main__":
    start_web_ui()