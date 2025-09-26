#!/usr/bin/env python3
"""
Quick file processing - just specify file path as argument
Usage: python quick_process.py "path/to/your/file.pdf"
"""
import os
import sys
import json
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pipeline_service import InvoiceProcessingPipeline
from config import Config

def main():
    """Quick process a single file"""
    if len(sys.argv) != 2:
        print("Usage: python quick_process.py \"path/to/your/file.pdf\"")
        print("\nSupported file types:")
        print("• PDF documents (.pdf)")
        print("• Excel spreadsheets (.xlsx, .xls)")
        print("• Word documents (.docx)")
        print("• Images (.png, .jpg, .jpeg)")
        sys.exit(1)
    
    file_path = sys.argv[1].strip('"').strip("'")
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        sys.exit(1)
    
    # Check file extension
    file_ext = Path(file_path).suffix.lower()
    supported_extensions = ['.pdf', '.xlsx', '.xls', '.docx', '.png', '.jpg', '.jpeg']
    
    if file_ext not in supported_extensions:
        print(f"❌ Unsupported file type: {file_ext}")
        print(f"Supported types: {', '.join(supported_extensions)}")
        sys.exit(1)
    
    try:
        print(f"🚀 Processing: {os.path.basename(file_path)}")
        
        # Initialize pipeline
        config = Config()
        pipeline = InvoiceProcessingPipeline(config)
        
        # Process file
        result = pipeline.process_single_file(file_path)
        
        # Display results
        print("\n" + "="*50)
        if result['status'] == 'success':
            print(f"✅ SUCCESS!")
            print(f"📄 File: {result['file_name']}")
            print(f"🏷️  Vendor: {result['vendor_type'].upper()}")
            print(f"⏱️  Time: {result['processing_time']:.2f}s")
            print(f"📁 Output: {result.get('output_file', 'N/A')}")
            
            # Show extracted data
            if 'extracted_data' in result:
                extracted = result['extracted_data']
                raw_text = extracted.get('raw_text', '')
                if raw_text:
                    preview = raw_text[:300] + "..." if len(raw_text) > 300 else raw_text
                    print(f"\n📝 Extracted Text Preview:")
                    print(f"'{preview}'")
        else:
            print(f"❌ FAILED!")
            print(f"📄 File: {result.get('file_name', 'Unknown')}")
            print(f"🚨 Error: {result.get('error', 'Unknown error')}")
        
        print("="*50)
        
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
