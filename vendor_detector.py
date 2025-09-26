"""
Vendor detection logic for different invoice types
"""
import re
from pathlib import Path
from typing import Optional
from config import VendorType

class VendorDetector:
    """Detects vendor type from file names and content"""
    
    def __init__(self):
        # Vendor-specific patterns
        self.vendor_patterns = {
            VendorType.UNFI: [
                r'unfi',
                r'united\s+natural\s+foods',
                r'natural\s+foods',
                r'whole\s+foods'
            ],
            VendorType.KEHE: [
                r'kehe',
                r'kehe\s+distributors',
                r'kehe\s+foods'
            ],
            VendorType.BIG_GEYSER: [
                r'big\s+geyser',
                r'geyser',
                r'water\s+company'
            ]
        }
        
        # File name patterns that might indicate vendor
        self.filename_patterns = {
            VendorType.UNFI: [
                r'unfi.*\.pdf$',
                r'unfi.*\.xlsx?$',
                r'natural.*foods.*\.pdf$'
            ],
            VendorType.KEHE: [
                r'kehe.*\.pdf$',
                r'kehe.*\.xlsx?$',
                r'kehe.*invoice.*\.pdf$'
            ],
            VendorType.BIG_GEYSER: [
                r'geyser.*\.pdf$',
                r'big.*geyser.*\.pdf$',
                r'water.*company.*\.pdf$'
            ]
        }
    
    def detect_vendor(self, file_path: str) -> VendorType:
        """
        Detect vendor type from file path and name
        
        Args:
            file_path: Path to the file
            
        Returns:
            VendorType: Detected vendor type
        """
        file_name = Path(file_path).name.lower()
        
        # First, try to detect from filename patterns
        for vendor, patterns in self.filename_patterns.items():
            for pattern in patterns:
                if re.search(pattern, file_name, re.IGNORECASE):
                    return vendor
        
        # If no pattern matches, return generic
        return VendorType.GENERIC
    
    def detect_vendor_from_content(self, content: str) -> VendorType:
        """
        Detect vendor type from file content (for future use)
        
        Args:
            content: Text content of the file
            
        Returns:
            VendorType: Detected vendor type
        """
        content_lower = content.lower()
        
        # Check for vendor-specific keywords in content
        for vendor, patterns in self.vendor_patterns.items():
            for pattern in patterns:
                if re.search(pattern, content_lower, re.IGNORECASE):
                    return vendor
        
        return VendorType.GENERIC
    
    def get_vendor_confidence(self, file_path: str) -> dict:
        """
        Get confidence scores for different vendors
        
        Args:
            file_path: Path to the file
            
        Returns:
            dict: Confidence scores for each vendor
        """
        file_name = Path(file_path).name.lower()
        confidence_scores = {}
        
        for vendor in VendorType:
            score = 0
            max_score = 0
            
            # Check filename patterns
            if vendor in self.filename_patterns:
                for pattern in self.filename_patterns[vendor]:
                    max_score += 1
                    if re.search(pattern, file_name, re.IGNORECASE):
                        score += 1
            
            # Check vendor patterns
            if vendor in self.vendor_patterns:
                for pattern in self.vendor_patterns[vendor]:
                    max_score += 1
                    if re.search(pattern, file_name, re.IGNORECASE):
                        score += 1
            
            confidence_scores[vendor.value] = score / max_score if max_score > 0 else 0
        
        return confidence_scores
    
    def is_supported_vendor(self, file_path: str) -> bool:
        """
        Check if the file appears to be from a supported vendor
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if vendor is supported
        """
        vendor = self.detect_vendor(file_path)
        return vendor != VendorType.GENERIC
    
    def get_vendor_specific_config(self, vendor: VendorType) -> dict:
        """
        Get vendor-specific configuration recommendations
        
        Args:
            vendor: Vendor type
            
        Returns:
            dict: Configuration recommendations
        """
        configs = {
            VendorType.UNFI: {
                'priority': 'high',
                'ocr_confidence_threshold': 0.8,
                'table_detection': True,
                'line_item_extraction': True,
                'special_handling': ['multi_page_invoices', 'complex_tables']
            },
            VendorType.KEHE: {
                'priority': 'high',
                'ocr_confidence_threshold': 0.8,
                'table_detection': True,
                'line_item_extraction': True,
                'special_handling': ['barcode_scanning', 'promotional_items']
            },
            VendorType.BIG_GEYSER: {
                'priority': 'medium',
                'ocr_confidence_threshold': 0.7,
                'table_detection': True,
                'line_item_extraction': False,
                'special_handling': ['water_delivery_schedules']
            },
            VendorType.GENERIC: {
                'priority': 'low',
                'ocr_confidence_threshold': 0.6,
                'table_detection': True,
                'line_item_extraction': False,
                'special_handling': []
            }
        }
        
        return configs.get(vendor, configs[VendorType.GENERIC])

