"""
File management utilities for the invoice processing pipeline
"""
import os
import shutil
from pathlib import Path
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class FileManager:
    """Manages file operations for the pipeline"""
    
    def __init__(self, pipeline_config):
        self.config = pipeline_config
        self.supported_extensions = pipeline_config.supported_extensions
    
    def get_supported_files(self, directory: str) -> List[str]:
        """
        Get all supported files from a directory
        
        Args:
            directory: Directory path to scan
            
        Returns:
            List of file paths
        """
        directory_path = Path(directory)
        
        if not directory_path.exists():
            logger.warning(f"Directory does not exist: {directory}")
            return []
        
        supported_files = []
        
        for file_path in directory_path.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                supported_files.append(str(file_path))
        
        logger.info(f"Found {len(supported_files)} supported files in {directory}")
        return supported_files
    
    def move_to_processed(self, file_path: str) -> bool:
        """
        Move file to processed directory
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if successful
        """
        try:
            source = Path(file_path)
            destination = Path(self.config.processed_directory) / source.name
            
            # Create processed directory if it doesn't exist
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Move file
            shutil.move(str(source), str(destination))
            logger.info(f"Moved {source.name} to processed directory")
            return True
            
        except Exception as e:
            logger.error(f"Error moving file to processed: {e}")
            return False
    
    def move_to_error(self, file_path: str) -> bool:
        """
        Move file to error directory
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if successful
        """
        try:
            source = Path(file_path)
            destination = Path(self.config.error_directory) / source.name
            
            # Create error directory if it doesn't exist
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Move file
            shutil.move(str(source), str(destination))
            logger.info(f"Moved {source.name} to error directory")
            return True
            
        except Exception as e:
            logger.error(f"Error moving file to error directory: {e}")
            return False
    
    def copy_file(self, source: str, destination: str) -> bool:
        """
        Copy file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            
        Returns:
            bool: True if successful
        """
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            # Create destination directory if it doesn't exist
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Copy file
            shutil.copy2(str(source_path), str(dest_path))
            logger.info(f"Copied {source_path.name} to {dest_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error copying file: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if successful
        """
        try:
            Path(file_path).unlink()
            logger.info(f"Deleted file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """
        Get file information
        
        Args:
            file_path: Path to the file
            
        Returns:
            dict: File information or None if error
        """
        try:
            path = Path(file_path)
            stat = path.stat()
            
            return {
                'name': path.name,
                'size': stat.st_size,
                'extension': path.suffix.lower(),
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'is_supported': path.suffix.lower() in self.supported_extensions
            }
            
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return None
    
    def cleanup_old_files(self, directory: str, days_old: int = 30) -> int:
        """
        Clean up old files from a directory
        
        Args:
            directory: Directory to clean
            days_old: Age threshold in days
            
        Returns:
            int: Number of files cleaned up
        """
        import time
        
        directory_path = Path(directory)
        if not directory_path.exists():
            return 0
        
        current_time = time.time()
        cutoff_time = current_time - (days_old * 24 * 60 * 60)
        
        cleaned_count = 0
        
        for file_path in directory_path.iterdir():
            if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    cleaned_count += 1
                    logger.info(f"Cleaned up old file: {file_path.name}")
                except Exception as e:
                    logger.error(f"Error cleaning up file {file_path.name}: {e}")
        
        logger.info(f"Cleaned up {cleaned_count} old files from {directory}")
        return cleaned_count
    
    def create_backup(self, file_path: str, backup_dir: str) -> Optional[str]:
        """
        Create a backup of a file
        
        Args:
            file_path: Path to the file
            backup_dir: Backup directory
            
        Returns:
            str: Path to backup file or None if error
        """
        try:
            source = Path(file_path)
            backup_path = Path(backup_dir) / source.name
            
            # Create backup directory if it doesn't exist
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Copy file
            shutil.copy2(str(source), str(backup_path))
            
            logger.info(f"Created backup: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return None
    
    def get_directory_stats(self, directory: str) -> dict:
        """
        Get statistics for a directory
        
        Args:
            directory: Directory path
            
        Returns:
            dict: Directory statistics
        """
        directory_path = Path(directory)
        
        if not directory_path.exists():
            return {'error': 'Directory does not exist'}
        
        total_files = 0
        supported_files = 0
        total_size = 0
        extension_counts = {}
        
        for file_path in directory_path.iterdir():
            if file_path.is_file():
                total_files += 1
                total_size += file_path.stat().st_size
                
                extension = file_path.suffix.lower()
                extension_counts[extension] = extension_counts.get(extension, 0) + 1
                
                if extension in self.supported_extensions:
                    supported_files += 1
        
        return {
            'total_files': total_files,
            'supported_files': supported_files,
            'unsupported_files': total_files - supported_files,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'extension_breakdown': extension_counts,
            'supported_extensions': self.supported_extensions
        }

