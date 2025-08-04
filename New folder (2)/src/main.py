"""
Main entry point for DEXIFY AI.
"""

import os
import sys
import argparse
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from chatbot import Chatbot
from config.config import MODEL_NAME, SYSTEM_PROMPT
from utils.logger import setup_logger
from web_ui import start_web_ui

# Set up logger
logger = setup_logger("main")

def parse_arguments():
    """
    Parse command line arguments.
    
    Returns:
        argparse.Namespace: Parsed arguments.
    """
    parser = argparse.ArgumentParser(description="DEXIFY AI - Powered by Ollama Deepseek-R1:14B")
    
    parser.add_argument(
        "--model",
        type=str,
        default=MODEL_NAME,
        help=f"Model name (default: {MODEL_NAME})"
    )
    
    parser.add_argument(
        "--system-prompt",
        type=str,
        default=SYSTEM_PROMPT,
        help="System prompt for the model"
    )
    
    parser.add_argument(
        "--todo-file",
        type=str,
        default="todo.md",
        help="Path to the todo.md file (default: todo.md)"
    )
    
    parser.add_argument(
        "--web-ui",
        action="store_true",
        help="Start the web UI"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for the web UI (default: 8000)"
    )
    
    parser.add_argument(
        "--theme",
        type=str,
        choices=["light", "dark", "auto"],
        default="auto",
        help="UI theme (default: auto)"
    )
    
    return parser.parse_args()

def display_welcome_message():
    """
    Display a welcome message in the console.
    """
    print("\n" + "=" * 60)
    print("                     DEXIFY AI")
    print("       Powered by Ollama with Deepseek-R1:14B")
    print("=" * 60)
    print("\nA powerful autonomous AI agent with advanced capabilities.")
    print("\nFeatures:")
    print("  • File operations and content extraction")
    print("  • Web search and browsing")
    print("  • System command execution")
    print("  • Data processing and analysis")
    print("  • Content creation")
    print("  • Task management")
    print("  • Interactive web interface")
    print("\n" + "=" * 60 + "\n")

def main():
    """
    Main function.
    """
    args = parse_arguments()
    
    try:
        display_welcome_message()
        
        if args.web_ui:
            # Start web UI
            logger.info(f"Starting DEXIFY AI web UI on port {args.port}...")
            start_web_ui(
                model_name=args.model,
                system_prompt=args.system_prompt,
                todo_file_path=args.todo_file,
                port=args.port
            )
        else:
            # Start interactive console
            chatbot = Chatbot(
                model_name=args.model,
                system_prompt=args.system_prompt,
                todo_file_path=args.todo_file
            )
            
            logger.info("Starting DEXIFY AI interactive console...")
            chatbot.run_interactive()
    
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        print("\nThank you for using DEXIFY AI. Goodbye!")
        sys.exit(0)
    
    except Exception as e:
        logger.error(f"Error in main: {e}")
        print(f"\nError: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()