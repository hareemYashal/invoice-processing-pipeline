#!/usr/bin/env python3
"""
Reducto Document Processor
A complete Python application to upload documents to Reducto and extract structured data.
"""

import os
import sys
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any
import requests


class ReductoDocumentProcessor:
    """Complete Reducto document processor using REST API."""
    
    def __init__(self, api_key: str):
        """
        Initialize the Reducto processor.
        
        Args:
            api_key (str): Your Reducto API key
        """
        self.api_key = api_key
        self.base_url = "https://platform.reducto.ai"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def check_connectivity(self) -> bool:
        """Check if we can connect to Reducto API."""
        try:
            print("🔍 Checking API connectivity...")
            response = requests.get(f"{self.base_url}/", timeout=10)
            print(f"   Status Code: {response.status_code}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ API connectivity check failed: {str(e)}")
            return False

    def upload_document(self, file_path: str, max_retries: int = 3) -> Optional[str]:
        """
        Upload a document to Reducto with retry mechanism.
        
        Args:
            file_path (str): Path to the document file
            max_retries (int): Maximum number of retry attempts
            
        Returns:
            Optional[str]: Document URL if successful, None otherwise
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"❌ Error: File '{file_path}' not found.")
            return None
        
        if not file_path.is_file():
            print(f"❌ Error: '{file_path}' is not a file.")
            return None
        
        print(f"📤 Uploading document: {file_path.name}")
        print(f"📁 File size: {file_path.stat().st_size / 1024:.2f} KB")
        
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    print(f"🔄 Retry attempt {attempt + 1}/{max_retries}")
                    time.sleep(2 ** attempt)  # Exponential backoff
                
                # Prepare the upload request
                upload_url = f"{self.base_url}/upload"
                files = {'file': (file_path.name, open(file_path, 'rb'), 'application/pdf')}
                headers_upload = {"Authorization": f"Bearer {self.api_key}"}
                
                print(f"📡 Uploading to: {upload_url}")
                response = requests.post(upload_url, files=files, headers=headers_upload, timeout=60)
                
                # Close the file
                files['file'][1].close()
                
                print(f"📊 Upload response status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    document_url = result.get('file_id')
                    if document_url:
                        print(f"✅ Document uploaded successfully!")
                        print(f"📄 Document URL: {document_url}")
                        return document_url
                    else:
                        print(f"⚠️ Upload successful but no document URL in response")
                        print(f"Full response: {result}")
                        return str(result)
                else:
                    print(f"❌ Upload failed with status {response.status_code}")
                    print(f"Response: {response.text}")
                    
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Upload attempt {attempt + 1} failed: {error_msg}")
                
                # Provide specific error information
                if "Connection error" in error_msg:
                    print("🔍 This appears to be a network connectivity issue.")
                    print("💡 Troubleshooting suggestions:")
                    print("   - Check your internet connection")
                    print("   - Verify firewall/proxy settings")
                    print("   - Try again in a few moments")
                elif "401" in error_msg or "Unauthorized" in error_msg:
                    print("🔍 This appears to be an authentication issue.")
                    print("💡 Check if your API key is correct and active.")
                elif "413" in error_msg or "too large" in error_msg.lower():
                    print("🔍 This appears to be a file size issue.")
                    print("💡 The file might be too large for upload.")
                elif "timeout" in error_msg.lower():
                    print("🔍 This appears to be a timeout issue.")
                    print("💡 The upload is taking too long. Try again or use a smaller file.")
                
                if attempt == max_retries - 1:
                    print(f"❌ All {max_retries} upload attempts failed.")
                    return None

    def parse_document(self, document_url: str) -> Optional[Dict[str, Any]]:
        """
        Parse a document using Reducto API.
        
        Args:
            document_url (str): URL of the uploaded document
            
        Returns:
            Optional[Dict]: Parsed document data if successful, None otherwise
        """
        try:
            print(f"🔍 Parsing document...")
            
            parse_url = f"{self.base_url}/parse"
            
            # Prepare the parse request with optimal settings
            payload = {
                "document_url": document_url,
                "options": {
                    "ocr_mode": "agentic",
                    "extraction_mode": "ocr",
                    "chunking": {
                        "chunk_mode": "variable",
                    }
                },
                "advanced_options": {
                    "ocr_system": "multilingual",
                    "table_output_format": "ai_json",
                    "merge_tables": True,
                },
                "experimental_options": {
                    "enable_checkboxes": True,
                    "return_figure_images": False,
                    "rotate_pages": True,
                }
            }
            
            print(f"📡 Parsing via: {parse_url}")
            response = requests.post(parse_url, json=payload, headers=self.headers, timeout=120)
            
            print(f"📊 Parse response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Document parsed successfully!")
                return result
            else:
                print(f"❌ Parse failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error parsing document: {str(e)}")
            return None

    def display_results(self, result: Dict[str, Any]) -> None:
        """Display the parsed results in a formatted way."""
        print("\n" + "="*60)
        print("📊 EXTRACTION RESULTS")
        print("="*60)
        
        # Display basic metadata
        if 'metadata' in result:
            print(f"\n📋 Document Metadata:")
            metadata = result['metadata']
            for key, value in metadata.items():
                print(f"   {key}: {value}")
        
        # Display text content
        if 'text' in result:
            print(f"\n📝 Extracted Text:")
            print("-" * 40)
            text = result['text']
            if isinstance(text, str):
                display_text = text[:1000] + "..." if len(text) > 1000 else text
                print(display_text)
            else:
                print(str(text))
        
        # Display tables if any
        if 'tables' in result and result['tables']:
            print(f"\n📊 Extracted Tables:")
            print("-" * 40)
            tables = result['tables']
            for i, table in enumerate(tables, 1):
                print(f"\nTable {i}:")
                if isinstance(table, dict) and 'data' in table:
                    for row in table['data'][:5]:
                        print("   " + " | ".join(str(cell) for cell in row))
                    if len(table['data']) > 5:
                        print("   ... (more rows)")
                else:
                    print(f"   {table}")
        
        # Display structured data from result
        if 'result' in result and 'chunks' in result['result']:
            print(f"\n📄 Structured Content:")
            print("-" * 40)
            chunks = result['result']['chunks']
            for i, chunk in enumerate(chunks, 1):
                print(f"\nChunk {i}:")
                content = chunk.get('content', '')
                display_content = content[:500] + "..." if len(content) > 500 else content
                print(f"   {display_content}")
        
        # Display other extracted data
        other_keys = [key for key in result.keys() if key not in ['metadata', 'text', 'tables', 'result']]
        if other_keys:
            print(f"\n🔍 Other Extracted Data:")
            print("-" * 40)
            for key in other_keys:
                if key in ['job_id', 'duration', 'usage']:
                    print(f"{key}: {result[key]}")
        
        print("\n" + "="*60)

    def save_results(self, result: Dict[str, Any], output_file: str = "extraction_results.json") -> None:
        """Save the results to a JSON file."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"💾 Results saved to: {output_file}")
        except Exception as e:
            print(f"❌ Error saving results: {str(e)}")

    def process_document(self, file_path: str, save_to_file: bool = True, 
                        output_file: str = "extraction_results.json") -> Optional[Dict[str, Any]]:
        """
        Complete document processing pipeline.
        
        Args:
            file_path (str): Path to the document file
            save_to_file (bool): Whether to save results to file
            output_file (str): Output file path
            
        Returns:
            Optional[Dict]: Parsed document data if successful, None otherwise
        """
        print("🚀 Starting Reducto Document Processing Pipeline")
        print("="*60)
        
        # Step 1: Check connectivity
        if not self.check_connectivity():
            print("⚠️ Proceeding despite connectivity issues...")
        
        # Step 2: Upload document
        document_url = self.upload_document(file_path)
        if not document_url:
            return None
        
        # Step 3: Parse document
        result = self.parse_document(document_url)
        if not result:
            return None
        
        # Step 4: Display results
        self.display_results(result)
        
        # Step 5: Save results if requested
        if save_to_file:
            self.save_results(result, output_file)
        
        print("\n🎉 Document processing completed successfully!")
        return result


def main():
    """Main function to run the document processor."""
    
    # Your Reducto API key
    API_KEY = "8f2b927bb8954faa7176cf414e81eb0dd14742ede9679966868599c971c83d33baaa99bf61d82ac55808f14a3ffe6460"
    
    # Initialize processor
    processor = ReductoDocumentProcessor(API_KEY)
    
    # Get file path from user
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("📁 Enter the path to your document: ").strip()
    
    # Validate file path
    if not file_path:
        print("❌ No file path provided.")
        return
    
    # Process the document
    result = processor.process_document(file_path)
    
    if result:
        print(f"\n✨ Successfully processed document: {Path(file_path).name}")
    else:
        print(f"\n❌ Failed to process document: {Path(file_path).name}")


if __name__ == "__main__":
    main()


