# DEXIFY AI

A powerful autonomous AI agent built with Ollama using the Deepseek-R1:14B model, designed to provide SuperNinja-like capabilities.

![Deepseek-R1 Model](https://ollama.com/assets/library/deepseek-r1/ba9ac535-ac57-4d42-9f36-20067c8eaa50)

## Features

- **Enhanced Web UI**: Modern interface with tabs, settings, and preview window
- **Project Management**: Create and manage projects with metadata and files
- **File Operations**: Read, write, and manipulate files of various formats
- **Web Search**: Search the web and extract content from webpages
- **System Commands**: Execute system commands and manage processes
- **Data Processing**: Process and analyze data from various sources
- **Content Creation**: Generate high-quality content with proper formatting
- **Task Management**: Track tasks and maintain a todo list
- **Browser Automation**: Interact with websites programmatically
- **User Settings**: Save and load user preferences

## System Requirements

Based on research, to run Deepseek-R1:14B efficiently:

- **Recommended**: GPU with 16GB VRAM
- **Minimum**: GPU with 12GB VRAM (will work but with limited space for other operations)
- **CPU-only**: Will run but very slowly (around 2-3 tokens per second)
- **RAM**: At least 16GB system RAM
- **Storage**: At least 10GB free space for the model
- **OS**: Windows, macOS, or Linux

## Installation

### Prerequisites

1. Python 3.8 or higher
2. [Ollama](https://ollama.com/download) installed on your system

### Automatic Installation

#### Linux/macOS

```bash
# Clone the repository
git clone https://github.com/yourusername/dexify-ai.git
cd dexify-ai

# Make the installation script executable
chmod +x install.sh

# Run the installation script
./install.sh
```

#### Windows

```bash
# Clone the repository
git clone https://github.com/yourusername/dexify-ai.git
cd dexify-ai

# Run the installation script
install.bat
```

### Manual Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/dexify-ai.git
   cd dexify-ai
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate.bat
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Pull the Deepseek-R1:14B model:
   ```bash
   ollama pull deepseek-r1:14b
   ```

5. Create a `.env` file:
   ```bash
   cp .env.example .env
   # Edit .env with your preferred settings
   ```

## Usage

### Web Interface (Recommended)

```bash
# Activate the virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate.bat

# Run DEXIFY AI with web UI
python src/main.py --web-ui

# Specify a custom port (default is 8000)
python src/main.py --web-ui --port 8080
```

The web interface provides:
- Chat interface with DEXIFY AI
- Settings management
- Task management
- Project management
- Preview window for web content and projects
- Help documentation

### Console Interface

```bash
# Activate the virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate.bat

# Run DEXIFY AI in console mode
python src/main.py
```

### Command-Line Options

```
usage: main.py [-h] [--model MODEL] [--system-prompt SYSTEM_PROMPT] [--todo-file TODO_FILE] [--web-ui] [--port PORT] [--theme {light,dark,auto}]

DEXIFY AI - Powered by Ollama Deepseek-R1:14B

optional arguments:
  -h, --help            show this help message and exit
  --model MODEL         Model name (default: deepseek-r1:14b)
  --system-prompt SYSTEM_PROMPT
                        System prompt for the model
  --todo-file TODO_FILE
                        Path to the todo.md file (default: todo.md)
  --web-ui              Start the web UI
  --port PORT           Port for the web UI (default: 8000)
  --theme {light,dark,auto}
                        UI theme (default: auto)
```

## Available Commands

When using DEXIFY AI, you can use the following commands:

- `/reset` - Reset the conversation history
- `/system [prompt]` - Get or set the system prompt
- `/search [query]` - Search the web
- `/extract [url]` - Extract content from a webpage
- `/execute [command]` - Execute a system command
- `/task add [task]` - Add a task
- `/task complete [task]` - Mark a task as completed
- `/task list` - List all tasks
- `/task progress` - Generate a progress report
- `/settings` - View or change settings
- `/project create [name]` - Create a new project
- `/project list` - List all projects
- `/project open [name]` - Open a project
- `/version` - Show version information
- `/help` - Show help text

## System Prompts

DEXIFY AI comes with several pre-configured system prompts:

- **Default**: Basic autonomous agent capabilities
- **SuperNinja**: Full-spectrum autonomous agent with advanced capabilities
- **Task-Focused**: Specialized in task management and execution
- **Creative Content**: Specialized in creative content creation
- **Technical Assistant**: Specialized in technical assistance and software development
- **Data Analysis**: Specialized in data analysis and visualization

To change the system prompt:

```bash
# Using the console interface
/system superninja

# Using command-line arguments
python src/main.py --system-prompt "superninja"
```

## Project Structure

```
dexify-ai/
├── config/
│   ├── config.py           # Configuration settings
│   └── system_prompts.py   # System prompts
├── models/
│   └── ollama_model.py     # Ollama model interface
├── src/
│   ├── chatbot.py          # Main chatbot class
│   ├── main.py             # Entry point
│   └── web_ui.py           # Web UI implementation
├── utils/
│   ├── browser_automation.py  # Browser automation utilities
│   ├── data_processor.py      # Data processing utilities
│   ├── env_manager.py         # Environment variables manager
│   ├── file_detector.py       # File type detection utilities
│   ├── file_operations.py     # File operations utilities
│   ├── logger.py              # Logging utilities
│   ├── system_commands.py     # System command utilities
│   ├── task_manager.py        # Task management utilities
│   └── web_search.py          # Web search utilities
├── projects/                # Project storage directory
├── .env.example            # Example environment variables
├── install.bat             # Windows installation script
├── install.sh              # Linux/macOS installation script
├── README.md               # This file
└── requirements.txt        # Python dependencies
```

## Extending DEXIFY AI

### Adding New Capabilities

1. Create a new utility module in the `utils/` directory
2. Import and use the module in `src/chatbot.py`
3. Add new commands to the `process_command` method in `src/chatbot.py`

### Customizing the Web UI

The web UI is built with Gradio. You can customize it by modifying `src/web_ui.py`.

### Using Different Models

You can use any model supported by Ollama:

```bash
# Pull a different model
ollama pull llama3:8b

# Run DEXIFY AI with the different model
python src/main.py --model llama3:8b
```

## Troubleshooting

### Common Issues

1. **Ollama not found**: Make sure Ollama is installed and in your PATH
2. **Model download fails**: Check your internet connection and disk space
3. **Out of memory**: Try a smaller model or increase your VRAM/RAM
4. **Slow responses**: Consider using a GPU or a smaller model
5. **Python-docx issues**: Make sure you have python-docx installed, not the older docx package

### Logs

Logs are stored in the `logs/` directory. Check them for detailed error information.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Ollama](https://ollama.com/) for making local LLMs accessible
- [DeepSeek](https://deepseek.com/) for the Deepseek-R1 model
- [Gradio](https://gradio.app/) for the web UI framework
- [Playwright](https://playwright.dev/) for browser automation
- [Pandas](https://pandas.pydata.org/) for data processing