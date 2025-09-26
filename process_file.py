#!/usr/bin/env python3
"""
Simple command-line interface for processing invoice files
"""
import os
import sys
import json
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pipeline_service import InvoiceProcessingPipeline
from config import Config

def get_file_input():
    """Get file path from user input"""
    print("\n" + "="*60)
    print("📄 INVOICE PROCESSING PIPELINE")
    print("="*60)
    print("\nSupported file types:")
    print("• PDF documents (.pdf)")
    print("• Excel spreadsheets (.xlsx, .xls)")
    print("• Word documents (.docx)")
    print("• Images (.png, .jpg, .jpeg)")
    
    while True:
        print("\n" + "-"*40)
        file_path = input("📁 Enter file path (or drag & drop file here): ").strip()
        
        # Remove quotes if user copied file path with quotes
        file_path = file_path.strip('"').strip("'")
        
        if not file_path:
            print("❌ Please enter a file path.")
            continue
            
        # Check if file exists
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            continue
            
        # Check if it's a file (not directory)
        if not os.path.isfile(file_path):
            print(f"❌ Path is not a file: {file_path}")
            continue
            
        # Check file extension
        file_ext = Path(file_path).suffix.lower()
        supported_extensions = ['.pdf', '.xlsx', '.xls', '.docx', '.png', '.jpg', '.jpeg']
        
        if file_ext not in supported_extensions:
            print(f"❌ Unsupported file type: {file_ext}")
            print(f"Supported types: {', '.join(supported_extensions)}")
            continue
            
        return file_path

def display_results(result):
    """Display processing results in a nice format"""
    print("\n" + "="*60)
    print("📊 PROCESSING RESULTS")
    print("="*60)
    
    if result['status'] == 'success':
        print(f"✅ Status: {result['status'].upper()}")
        print(f"📄 File: {result['file_name']}")
        print(f"🏷️  Vendor Type: {result['vendor_type'].upper()}")
        print(f"⏱️  Processing Time: {result['processing_time']:.2f} seconds")
        print(f"🆔 Job ID: {result.get('job_id', 'N/A')}")
        print(f"📁 Output File: {result.get('output_file', 'N/A')}")
        
        # Display extracted data summary
        if 'extracted_data' in result:
            extracted = result['extracted_data']
            print(f"\n📋 EXTRACTED DATA SUMMARY:")
            print(f"• Raw Text Length: {len(extracted.get('raw_text', ''))} characters")
            print(f"• Tables Found: {len(extracted.get('tables', []))}")
            print(f"• Metadata Fields: {len(extracted.get('metadata', {}))}")
            
            # Show a preview of extracted text
            raw_text = extracted.get('raw_text', '')
            if raw_text:
                preview = raw_text[:200] + "..." if len(raw_text) > 200 else raw_text
                print(f"\n📝 Text Preview:")
                print(f"'{preview}'")
        
        print(f"\n💾 Full results saved to: {result.get('output_file', 'N/A')}")
        
    else:
        print(f"❌ Status: {result['status'].upper()}")
        print(f"📄 File: {result.get('file_name', 'Unknown')}")
        print(f"🏷️  Vendor Type: {result.get('vendor_type', 'Unknown')}")
        print(f"🚨 Error: {result.get('error', 'Unknown error')}")
        
        if 'stack_trace' in result:
            print(f"\n🔍 Stack Trace:")
            print(result['stack_trace'])

def main():
    """Main function"""
    try:
        # Initialize configuration and pipeline
        print("🚀 Initializing Invoice Processing Pipeline...")
        config = Config()
        pipeline = InvoiceProcessingPipeline(config)
        
        # Check API key
        if not config.reducto.api_key or config.reducto.api_key == 'your_reducto_api_key_here':
            print("\n⚠️  WARNING: Reducto API key not set!")
            print("Set it with: set REDUCTO_API_KEY=your_key_here")
            print("Processing will fail without a valid API key.")
            
            response = input("\nDo you want to continue anyway? (y/N): ").strip().lower()
            if response not in ['y', 'yes']:
                print("Exiting...")
                return
        
        # Get file from user
        file_path = get_file_input()
        
        # Process the file
        print(f"\n🔄 Processing file: {os.path.basename(file_path)}")
        print("This may take a few moments...")
        
        result = pipeline.process_single_file(file_path)
        
        # Display results
        display_results(result)
        
        # Ask if user wants to process another file
        while True:
            print("\n" + "-"*40)
            another = input("🔄 Process another file? (y/N): ").strip().lower()
            if another in ['y', 'yes']:
                file_path = get_file_input()
                print(f"\n🔄 Processing file: {os.path.basename(file_path)}")
                result = pipeline.process_single_file(file_path)
                display_results(result)
            else:
                break
                
        print("\n👋 Thank you for using Invoice Processing Pipeline!")
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
