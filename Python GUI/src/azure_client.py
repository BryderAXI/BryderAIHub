"""
Azure Functions client for document classification.
"""
import requests
import os
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class AzureClient:
    """Client to interact with Azure Functions for document classification."""
    
    def __init__(self, function_url: str, api_key: str):
        """
        Initialize Azure client.
        
        Args:
            function_url: URL of the Azure Function
            api_key: API key for authentication
        """
        self.function_url = function_url
        self.api_key = api_key
        self.headers = {
            "x-api-key": api_key,
            "Content-Type": "application/octet-stream"
        }
    
    def classify_document(self, file_path: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Send a document to Azure Function for classification.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Tuple of (success: bool, classification: str, error_message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, None, f"File not found: {file_path}"
            
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return False, None, "File is empty"
            
            logger.info(f"Sending file {file_path} to Azure Function...")
            
            with open(file_path, "rb") as f:
                files = {
                    "file": (os.path.basename(file_path), f, "application/octet-stream")
                }
                response = requests.post(
                    self.function_url,
                    files=files,
                    headers={"x-api-key": self.api_key},
                    timeout=30
                )
            
            if response.status_code == 200:
                result = response.json()
                classification = result.get("classification", "unknown")
                logger.info(f"Classification result: {classification}")
                return True, classification, None
            else:
                error_msg = f"Azure Function returned status {response.status_code}: {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except requests.exceptions.Timeout:
            error_msg = "Request timed out. Azure Function may be unavailable."
            logger.error(error_msg)
            return False, None, error_msg
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error. Check your internet connection and Azure URL."
            logger.error(error_msg)
            return False, None, error_msg
        except Exception as e:
            error_msg = f"Error during classification: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
