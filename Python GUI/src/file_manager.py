"""
File manager for handling document operations.
"""
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class FileManager:
    """Handle file operations like renaming based on classification."""
    
    @staticmethod
    def rename_file(original_path: str, classification: str) -> Optional[str]:
        """
        Rename a file to include its classification.
        
        Args:
            original_path: Path to the original file
            classification: Classification label
            
        Returns:
            Path to the renamed file, or None if rename failed
        """
        try:
            if not os.path.exists(original_path):
                logger.error(f"File not found: {original_path}")
                return None
            
            directory = os.path.dirname(original_path)
            filename = os.path.basename(original_path)
            name, ext = os.path.splitext(filename)
            
            # Create new filename with classification
            new_filename = f"{name}_[{classification}]{ext}"
            new_path = os.path.join(directory, new_filename)
            
            # Handle duplicate filenames
            counter = 1
            while os.path.exists(new_path):
                new_filename = f"{name}_[{classification}]_{counter}{ext}"
                new_path = os.path.join(directory, new_filename)
                counter += 1
            
            os.rename(original_path, new_path)
            logger.info(f"File renamed: {original_path} -> {new_path}")
            return new_path
            
        except OSError as e:
            logger.error(f"Error renaming file: {str(e)}")
            return None
    
    @staticmethod
    def get_supported_files(directory: str, supported_formats: list) -> list:
        """
        Get list of supported files in directory.
        
        Args:
            directory: Directory path
            supported_formats: List of supported file extensions
            
        Returns:
            List of file paths
        """
        files = []
        try:
            if os.path.isdir(directory):
                for file in os.listdir(directory):
                    file_path = os.path.join(directory, file)
                    if os.path.isfile(file_path):
                        _, ext = os.path.splitext(file)
                        if ext.lower() in supported_formats:
                            files.append(file_path)
        except OSError as e:
            logger.error(f"Error reading directory: {str(e)}")
        
        return sorted(files)
