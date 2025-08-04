"""
Utility for managing environment variables and configuration.
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, Optional, Union
from dotenv import load_dotenv, set_key
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("env_manager")

class EnvManager:
    """
    Class for managing environment variables and configuration.
    """
    
    def __init__(self, env_file: str = ".env"):
        """
        Initialize the EnvManager.
        
        Args:
            env_file (str, optional): Path to the .env file. Defaults to ".env".
        """
        self.env_file = env_file
        self.load_env()
    
    def load_env(self) -> bool:
        """
        Load environment variables from .env file.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            # Check if .env file exists
            if not os.path.exists(self.env_file):
                logger.warning(f".env file not found at {self.env_file}")
                return False
            
            # Load environment variables
            load_dotenv(self.env_file)
            logger.info(f"Loaded environment variables from {self.env_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error loading environment variables: {e}")
            return False
    
    def get_env(self, key: str, default: Any = None) -> Any:
        """
        Get an environment variable.
        
        Args:
            key (str): Environment variable key.
            default (Any, optional): Default value if not found. Defaults to None.
            
        Returns:
            Any: Environment variable value or default.
        """
        return os.environ.get(key, default)
    
    def set_env(self, key: str, value: str) -> bool:
        """
        Set an environment variable.
        
        Args:
            key (str): Environment variable key.
            value (str): Environment variable value.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            os.environ[key] = value
            
            # Update .env file if it exists
            if os.path.exists(self.env_file):
                set_key(self.env_file, key, value)
            
            logger.info(f"Set environment variable {key}")
            return True
        
        except Exception as e:
            logger.error(f"Error setting environment variable {key}: {e}")
            return False
    
    def get_all_env(self) -> Dict[str, str]:
        """
        Get all environment variables.
        
        Returns:
            Dict[str, str]: Dictionary of environment variables.
        """
        return dict(os.environ)
    
    def create_env_file(self, env_vars: Dict[str, str]) -> bool:
        """
        Create a new .env file with the specified environment variables.
        
        Args:
            env_vars (Dict[str, str]): Dictionary of environment variables.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            with open(self.env_file, "w") as f:
                for key, value in env_vars.items():
                    f.write(f"{key}={value}\n")
            
            logger.info(f"Created .env file at {self.env_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating .env file: {e}")
            return False
    
    def create_env_example(self, env_vars: Dict[str, str]) -> bool:
        """
        Create a .env.example file with the specified environment variables.
        
        Args:
            env_vars (Dict[str, str]): Dictionary of environment variables.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            example_file = f"{self.env_file}.example"
            
            with open(example_file, "w") as f:
                for key, value in env_vars.items():
                    f.write(f"{key}=your_{key.lower()}_here\n")
            
            logger.info(f"Created .env.example file at {example_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating .env.example file: {e}")
            return False
    
    def load_config_from_json(self, config_file: str) -> Dict[str, Any]:
        """
        Load configuration from a JSON file.
        
        Args:
            config_file (str): Path to the JSON configuration file.
            
        Returns:
            Dict[str, Any]: Configuration dictionary.
        """
        try:
            if not os.path.exists(config_file):
                logger.warning(f"Config file not found at {config_file}")
                return {}
            
            with open(config_file, "r") as f:
                config = json.load(f)
            
            logger.info(f"Loaded configuration from {config_file}")
            return config
        
        except Exception as e:
            logger.error(f"Error loading configuration from {config_file}: {e}")
            return {}
    
    def save_config_to_json(self, config: Dict[str, Any], config_file: str) -> bool:
        """
        Save configuration to a JSON file.
        
        Args:
            config (Dict[str, Any]): Configuration dictionary.
            config_file (str): Path to the JSON configuration file.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            with open(config_file, "w") as f:
                json.dump(config, f, indent=4)
            
            logger.info(f"Saved configuration to {config_file}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving configuration to {config_file}: {e}")
            return False
    
    def get_config_value(self, config: Dict[str, Any], key_path: str, default: Any = None) -> Any:
        """
        Get a value from a nested configuration dictionary using a dot-separated key path.
        
        Args:
            config (Dict[str, Any]): Configuration dictionary.
            key_path (str): Dot-separated key path (e.g., "database.host").
            default (Any, optional): Default value if not found. Defaults to None.
            
        Returns:
            Any: Configuration value or default.
        """
        try:
            keys = key_path.split(".")
            value = config
            
            for key in keys:
                if isinstance(value, dict) and key in value:
                    value = value[key]
                else:
                    return default
            
            return value
        
        except Exception as e:
            logger.error(f"Error getting config value for {key_path}: {e}")
            return default
    
    def set_config_value(self, config: Dict[str, Any], key_path: str, value: Any) -> Dict[str, Any]:
        """
        Set a value in a nested configuration dictionary using a dot-separated key path.
        
        Args:
            config (Dict[str, Any]): Configuration dictionary.
            key_path (str): Dot-separated key path (e.g., "database.host").
            value (Any): Value to set.
            
        Returns:
            Dict[str, Any]: Updated configuration dictionary.
        """
        try:
            keys = key_path.split(".")
            current = config
            
            # Navigate to the nested dictionary
            for i, key in enumerate(keys[:-1]):
                if key not in current or not isinstance(current[key], dict):
                    current[key] = {}
                current = current[key]
            
            # Set the value
            current[keys[-1]] = value
            
            return config
        
        except Exception as e:
            logger.error(f"Error setting config value for {key_path}: {e}")
            return config