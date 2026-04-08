"""
Configuration manager for loading settings from config files.
"""
import yaml
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manage application configuration."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize config manager.
        
        Args:
            config_path: Path to the YAML config file
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self) -> bool:
        """
        Load configuration from YAML file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(self.config_path):
                logger.warning(f"Config file not found at {self.config_path}")
                self._set_defaults()
                return False
            
            with open(self.config_path, "r") as f:
                self.config = yaml.safe_load(f) or {}
            
            logger.info(f"Configuration loaded from {self.config_path}")
            return True
            
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML config: {str(e)}")
            self._set_defaults()
            return False
        except Exception as e:
            logger.error(f"Error loading config: {str(e)}")
            self._set_defaults()
            return False
    
    def _set_defaults(self):
        """Set default configuration values."""
        self.config = {
            "azure": {
                "production": {
                    "function_url": "",
                    "api_key": ""
                },
                "hr": {
                    "function_url": "",
                    "api_key": ""
                }
            },
            "application": {
                "window_size": [900, 700],
                "supported_formats": [".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"]
            }
        }
    
    def get_azure_config(self, environment: str) -> Optional[Dict[str, str]]:
        """
        Get Azure configuration for a specific environment.
        
        Args:
            environment: Environment name ("production" or "hr")
            
        Returns:
            Azure config dict or None
        """
        try:
            return self.config.get("azure", {}).get(environment)
        except Exception as e:
            logger.error(f"Error getting Azure config: {str(e)}")
            return None
    
    def get_app_config(self, key: str) -> Any:
        """
        Get application configuration value.
        
        Args:
            key: Configuration key
            
        Returns:
            Configuration value or None
        """
        try:
            return self.config.get("application", {}).get(key)
        except Exception as e:
            logger.error(f"Error getting app config: {str(e)}")
            return None
    
    def validate_config(self) -> bool:
        """
        Validate that required configuration is present.
        
        Returns:
            True if valid, False otherwise
        """
        try:
            for env in ["production", "hr"]:
                azure_config = self.get_azure_config(env)
                if not azure_config:
                    logger.warning(f"Missing Azure config for {env}")
                elif not azure_config.get("function_url"):
                    logger.warning(f"Missing function_url for {env}")
            
            return True
        except Exception as e:
            logger.error(f"Error validating config: {str(e)}")
            return False
