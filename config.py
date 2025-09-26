"""
Configuration management for the Reducto Pipeline Integration
"""
import os
from typing import Dict, Any
from dataclasses import dataclass
from enum import Enum

class VendorType(Enum):
    UNFI = "unfi"
    KEHE = "kehe"
    BIG_GEYSER = "big_geyser"
    GENERIC = "generic"

@dataclass
class ReductoConfig:
    """Reducto API configuration"""
    api_key: str
    base_url: str = "https://platform.reducto.ai"
    timeout: int = 120
    max_retries: int = 3

@dataclass
class DatabaseConfig:
    """Database configuration"""
    host: str
    port: int
    database: str
    username: str
    password: str

@dataclass
class PipelineConfig:
    """Main pipeline configuration"""
    input_directory: str
    output_directory: str
    processed_directory: str
    error_directory: str
    batch_size: int = 10
    supported_extensions: list = None
    
    def __post_init__(self):
        if self.supported_extensions is None:
            self.supported_extensions = ['.pdf', '.xlsx', '.xls', '.docx', '.png', '.jpg', '.jpeg']

class Config:
    """Main configuration class"""
    
    def __init__(self):
        self.reducto = ReductoConfig(
            api_key=os.getenv('REDUCTO_API_KEY', '8f2b927bb8954faa7176cf414e81eb0dd14742ede9679966868599c971c83d33baaa99bf61d82ac55808f14a3ffe6460')
        )
        
        self.database = DatabaseConfig(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', '5432')),
            database=os.getenv('DB_NAME', 'invoice_processing'),
            username=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'password')
        )
        
        self.pipeline = PipelineConfig(
            input_directory=os.getenv('INPUT_DIR', './input'),
            output_directory=os.getenv('OUTPUT_DIR', './output'),
            processed_directory=os.getenv('PROCESSED_DIR', './processed'),
            error_directory=os.getenv('ERROR_DIR', './error'),
            batch_size=int(os.getenv('BATCH_SIZE', '10'))
        )
        
        # Vendor-specific configurations
        self.vendor_configs = {
            VendorType.UNFI: {
                'ocr_mode': 'agentic',
                'extraction_mode': 'ocr',
                'table_output_format': 'ai_json',
                'merge_tables': True,
                'enable_checkboxes': True
            },
            VendorType.KEHE: {
                'ocr_mode': 'agentic',
                'extraction_mode': 'ocr',
                'table_output_format': 'ai_json',
                'merge_tables': True,
                'enable_checkboxes': True
            },
            VendorType.BIG_GEYSER: {
                'ocr_mode': 'agentic',
                'extraction_mode': 'ocr',
                'table_output_format': 'ai_json',
                'merge_tables': True,
                'enable_checkboxes': True
            },
            VendorType.GENERIC: {
                'ocr_mode': 'agentic',
                'extraction_mode': 'ocr',
                'table_output_format': 'ai_json',
                'merge_tables': True,
                'enable_checkboxes': True
            }
        }
    
    def get_vendor_config(self, vendor: VendorType) -> Dict[str, Any]:
        """Get configuration for specific vendor"""
        return self.vendor_configs.get(vendor, self.vendor_configs[VendorType.GENERIC])

