"""
Interface for interacting with Ollama models.
"""

import requests
import json
from typing import Dict, Any, List, Optional, Union, Tuple
import time
from config.config import OLLAMA_HOST, MODEL_NAME, MAX_TOKENS, TEMPERATURE, TOP_P, SYSTEM_PROMPT
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("ollama_model")

class OllamaModel:
    """
    Class for interacting with Ollama models.
    """
    
    def __init__(
        self,
        model_name: str = MODEL_NAME,
        host: str = OLLAMA_HOST,
        system_prompt: str = SYSTEM_PROMPT,
        max_tokens: int = MAX_TOKENS,
        temperature: float = TEMPERATURE,
        top_p: float = TOP_P
    ):
        """
        Initialize the OllamaModel.
        
        Args:
            model_name (str, optional): Name of the model. Defaults to MODEL_NAME.
            host (str, optional): Ollama host URL. Defaults to OLLAMA_HOST.
            system_prompt (str, optional): System prompt. Defaults to SYSTEM_PROMPT.
            max_tokens (int, optional): Maximum number of tokens to generate. Defaults to MAX_TOKENS.
            temperature (float, optional): Temperature for sampling. Defaults to TEMPERATURE.
            top_p (float, optional): Top-p sampling. Defaults to TOP_P.
        """
        self.model_name = model_name
        self.host = host
        self.system_prompt = system_prompt
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.conversation_history = []
        
        # Check if Ollama is running
        self.check_ollama_status()
    
    def check_ollama_status(self) -> bool:
        """
        Check if Ollama is running.
        
        Returns:
            bool: True if Ollama is running, False otherwise.
        """
        try:
            response = requests.get(f"{self.host}/api/tags")
            if response.status_code == 200:
                logger.info("Ollama is running")
                return True
            else:
                logger.error(f"Ollama returned status code {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error connecting to Ollama: {e}")
            return False
    
    def list_models(self) -> List[str]:
        """
        List available models.
        
        Returns:
            List[str]: List of model names.
        """
        try:
            response = requests.get(f"{self.host}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [model["name"] for model in models]
            else:
                logger.error(f"Failed to list models: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    def check_model_exists(self, model_name: str = None) -> bool:
        """
        Check if a model exists.
        
        Args:
            model_name (str, optional): Name of the model. Defaults to None.
            
        Returns:
            bool: True if the model exists, False otherwise.
        """
        if model_name is None:
            model_name = self.model_name
        
        models = self.list_models()
        return model_name in models
    
    def pull_model(self, model_name: str = None) -> bool:
        """
        Pull a model from Ollama.
        
        Args:
            model_name (str, optional): Name of the model. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        if model_name is None:
            model_name = self.model_name
        
        try:
            logger.info(f"Pulling model {model_name}...")
            response = requests.post(
                f"{self.host}/api/pull",
                json={"name": model_name}
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully pulled model {model_name}")
                return True
            else:
                logger.error(f"Failed to pull model {model_name}: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error pulling model {model_name}: {e}")
            return False
    
    def generate(self, prompt: str, stream: bool = False) -> Union[str, Dict[str, Any]]:
        """
        Generate a response from the model.
        
        Args:
            prompt (str): Prompt to send to the model.
            stream (bool, optional): Whether to stream the response. Defaults to False.
            
        Returns:
            Union[str, Dict[str, Any]]: Generated response or response object.
        """
        try:
            # Add prompt to conversation history
            self.conversation_history.append({"role": "user", "content": prompt})
            
            # Prepare request
            request_data = {
                "model": self.model_name,
                "messages": self.conversation_history,
                "stream": stream,
                "options": {
                    "temperature": self.temperature,
                    "top_p": self.top_p,
                    "num_predict": self.max_tokens
                }
            }
            
            if self.system_prompt:
                request_data["system"] = self.system_prompt
            
            # Send request
            response = requests.post(
                f"{self.host}/api/chat",
                json=request_data
            )
            
            if response.status_code != 200:
                logger.error(f"Error generating response: {response.status_code}")
                return f"Error: {response.status_code}"
            
            # Process response
            if stream:
                return response
            else:
                response_json = response.json()
                response_text = response_json.get("message", {}).get("content", "")
                
                # Add response to conversation history
                self.conversation_history.append({"role": "assistant", "content": response_text})
                
                return response_text
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error: {str(e)}"
    
    def generate_stream(self, prompt: str) -> str:
        """
        Generate a response from the model with streaming.
        
        Args:
            prompt (str): Prompt to send to the model.
            
        Returns:
            str: Generated response.
        """
        try:
            response = self.generate(prompt, stream=True)
            
            if isinstance(response, str):
                return response  # Error occurred
            
            full_response = ""
            for line in response.iter_lines():
                if line:
                    line_json = json.loads(line)
                    if "message" in line_json and "content" in line_json["message"]:
                        content = line_json["message"]["content"]
                        full_response += content
                        print(content, end="", flush=True)
            
            print()  # New line at the end
            
            # Add response to conversation history
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
            return full_response
        
        except Exception as e:
            logger.error(f"Error generating streaming response: {e}")
            return f"Error: {str(e)}"
    
    def reset_conversation(self) -> None:
        """
        Reset the conversation history.
        """
        self.conversation_history = []
        logger.info("Conversation history reset")
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Get the conversation history.
        
        Returns:
            List[Dict[str, str]]: Conversation history.
        """
        return self.conversation_history
    
    def set_system_prompt(self, system_prompt: str) -> None:
        """
        Set the system prompt.
        
        Args:
            system_prompt (str): System prompt.
        """
        self.system_prompt = system_prompt
        logger.info("System prompt updated")
    
    def set_model_parameters(
        self,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> None:
        """
        Set model parameters.
        
        Args:
            temperature (Optional[float], optional): Temperature for sampling. Defaults to None.
            top_p (Optional[float], optional): Top-p sampling. Defaults to None.
            max_tokens (Optional[int], optional): Maximum number of tokens to generate. Defaults to None.
        """
        if temperature is not None:
            self.temperature = temperature
        
        if top_p is not None:
            self.top_p = top_p
        
        if max_tokens is not None:
            self.max_tokens = max_tokens
        
        logger.info("Model parameters updated")
    
    def get_model_info(self, model_name: str = None) -> Dict[str, Any]:
        """
        Get information about a model.
        
        Args:
            model_name (str, optional): Name of the model. Defaults to None.
            
        Returns:
            Dict[str, Any]: Model information.
        """
        if model_name is None:
            model_name = self.model_name
        
        try:
            response = requests.post(
                f"{self.host}/api/show",
                json={"name": model_name}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get model info: {response.status_code}")
                return {}
        
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {}
    
    def embed(self, text: str) -> List[float]:
        """
        Generate embeddings for text.
        
        Args:
            text (str): Text to embed.
            
        Returns:
            List[float]: Embeddings.
        """
        try:
            response = requests.post(
                f"{self.host}/api/embeddings",
                json={
                    "model": self.model_name,
                    "prompt": text
                }
            )
            
            if response.status_code == 200:
                return response.json().get("embedding", [])
            else:
                logger.error(f"Failed to generate embeddings: {response.status_code}")
                return []
        
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return []