"""
Main pipeline service for processing invoices with Reducto integration
"""
import os
import json
import logging
import traceback
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import requests

from reducto_document_processor import ReductoDocumentProcessor
from config import Config, VendorType
from database import InvoiceDatabase
from vendor_detector import VendorDetector
from file_manager import FileManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class InvoiceProcessingPipeline:
    """Main pipeline service for invoice processing"""
    
    def __init__(self, config: Config):
        self.config = config
        self.db = InvoiceDatabase()
        self.file_manager = FileManager(config.pipeline)
        self.vendor_detector = VendorDetector()
        self.reducto_processor = ReductoDocumentProcessor(config.reducto.api_key)
        
        # Create necessary directories
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories for processing"""
        directories = [
            self.config.pipeline.input_directory,
            self.config.pipeline.output_directory,
            self.config.pipeline.processed_directory,
            self.config.pipeline.error_directory
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {directory}")
    
    def detect_vendor(self, file_path: str) -> VendorType:
        """Detect vendor type from file name or content"""
        return self.vendor_detector.detect_vendor(file_path)
    
    def process_single_file(self, file_path: str) -> Dict[str, Any]:
        """Process a single invoice file"""
        file_name = Path(file_path).name
        logger.info(f"Processing file: {file_name}")
        
        try:
            # Detect vendor
            vendor_type = self.detect_vendor(file_path)
            logger.info(f"Detected vendor: {vendor_type.value}")
            
            # Save initial record
            record_id = self.db.save_processed_invoice(
                file_name=file_name,
                file_path=file_path,
                vendor_type=vendor_type.value,
                processing_status="processing"
            )
            
            # Get vendor-specific configuration
            vendor_config = self.config.get_vendor_config(vendor_type)
            
            # Process with Reducto
            start_time = time.time()
            result = self.reducto_processor.process_document(
                file_path=file_path,
                save_to_file=False  # We'll handle saving ourselves
            )
            processing_time = time.time() - start_time
            
            if result:
                # Extract structured data
                extracted_data = self._extract_structured_data(result, vendor_type)
                
                # Save results
                self.db.update_processing_status(
                    file_name=file_name,
                    status="completed",
                    job_id=result.get('job_id'),
                    duration=processing_time,
                    credits_used=result.get('usage', {}).get('credits', 0)
                )
                
                # Save extracted data
                self.db.save_processed_invoice(
                    file_name=file_name,
                    file_path=file_path,
                    vendor_type=vendor_type.value,
                    processing_status="completed",
                    job_id=result.get('job_id'),
                    duration=processing_time,
                    credits_used=result.get('usage', {}).get('credits', 0),
                    raw_data=result,
                    extracted_data=extracted_data
                )
                
                # Move file to processed directory
                self.file_manager.move_to_processed(file_path)
                
                # Save JSON output
                output_file = self._save_json_output(file_name, result, extracted_data)
                
                logger.info(f"Successfully processed {file_name} in {processing_time:.2f}s")
                
                return {
                    'status': 'success',
                    'file_name': file_name,
                    'vendor_type': vendor_type.value,
                    'processing_time': processing_time,
                    'job_id': result.get('job_id'),
                    'output_file': output_file,
                    'extracted_data': extracted_data
                }
            else:
                # Processing failed
                self.db.update_processing_status(
                    file_name=file_name,
                    status="failed"
                )
                
                # Move file to error directory
                self.file_manager.move_to_error(file_path)
                
                logger.error(f"Failed to process {file_name}")
                
                return {
                    'status': 'failed',
                    'file_name': file_name,
                    'vendor_type': vendor_type.value,
                    'error': 'Reducto processing failed'
                }
                
        except Exception as e:
            error_msg = str(e)
            stack_trace = traceback.format_exc()
            
            logger.error(f"Error processing {file_name}: {error_msg}")
            
            # Save error to database
            self.db.save_processing_error(
                file_name=file_name,
                file_path=file_path,
                error_type=type(e).__name__,
                error_message=error_msg,
                stack_trace=stack_trace
            )
            
            # Update processing status
            self.db.update_processing_status(
                file_name=file_name,
                status="error"
            )
            
            # Move file to error directory
            self.file_manager.move_to_error(file_path)
            
            return {
                'status': 'error',
                'file_name': file_name,
                'error': error_msg,
                'stack_trace': stack_trace
            }
    
    def _extract_structured_data(self, result: Dict[str, Any], vendor_type: VendorType) -> Dict[str, Any]:
        """Extract structured data based on vendor type"""
        extracted = {
            'vendor_type': vendor_type.value,
            'extraction_timestamp': datetime.now().isoformat(),
            'raw_text': '',
            'tables': [],
            'metadata': {}
        }
        
        # Extract text content
        if 'result' in result and 'chunks' in result['result']:
            chunks = result['result']['chunks']
            extracted['raw_text'] = '\n\n'.join([chunk.get('content', '') for chunk in chunks])
        
        # Extract tables
        if 'tables' in result:
            extracted['tables'] = result['tables']
        
        # Extract metadata
        if 'metadata' in result:
            extracted['metadata'] = result['metadata']
        
        # Vendor-specific extraction
        if vendor_type == VendorType.UNFI:
            extracted.update(self._extract_unfi_data(result))
        elif vendor_type == VendorType.KEHE:
            extracted.update(self._extract_kehe_data(result))
        elif vendor_type == VendorType.BIG_GEYSER:
            extracted.update(self._extract_big_geyser_data(result))
        
        return extracted
    
    def _extract_unfi_data(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract UNFI-specific data"""
        # Add UNFI-specific extraction logic here
        return {'vendor_specific': 'unfi_extraction'}
    
    def _extract_kehe_data(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract KeHE-specific data"""
        # Add KeHE-specific extraction logic here
        return {'vendor_specific': 'kehe_extraction'}
    
    def _extract_big_geyser_data(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract Big Geyser-specific data"""
        # Add Big Geyser-specific extraction logic here
        return {'vendor_specific': 'big_geyser_extraction'}
    
    def _save_json_output(self, file_name: str, result: Dict[str, Any], extracted_data: Dict[str, Any]) -> str:
        """Save JSON output to output directory"""
        output_data = {
            'file_name': file_name,
            'processing_timestamp': datetime.now().isoformat(),
            'raw_result': result,
            'extracted_data': extracted_data
        }
        
        output_file = Path(self.config.pipeline.output_directory) / f"{Path(file_name).stem}_processed.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        return str(output_file)
    
    def process_batch(self, file_paths: List[str], max_workers: int = 3) -> List[Dict[str, Any]]:
        """Process multiple files in parallel"""
        logger.info(f"Processing batch of {len(file_paths)} files with {max_workers} workers")
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_file = {
                executor.submit(self.process_single_file, file_path): file_path 
                for file_path in file_paths
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error in batch processing {file_path}: {e}")
                    results.append({
                        'status': 'error',
                        'file_name': Path(file_path).name,
                        'error': str(e)
                    })
        
        return results
    
    def process_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """Process all supported files in a directory"""
        file_paths = self.file_manager.get_supported_files(directory_path)
        logger.info(f"Found {len(file_paths)} files to process in {directory_path}")
        
        return self.process_batch(file_paths)
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        return self.db.get_processing_stats()
    
    def get_recent_errors(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent processing errors"""
        return self.db.get_processing_errors(limit=limit)
    
    def run_continuous_processing(self, check_interval: int = 60):
        """Run continuous processing of input directory"""
        logger.info(f"Starting continuous processing (checking every {check_interval}s)")
        
        while True:
            try:
                # Check for new files
                new_files = self.file_manager.get_supported_files(self.config.pipeline.input_directory)
                
                if new_files:
                    logger.info(f"Found {len(new_files)} new files to process")
                    results = self.process_batch(new_files)
                    
                    # Log summary
                    successful = len([r for r in results if r['status'] == 'success'])
                    failed = len([r for r in results if r['status'] in ['failed', 'error']])
                    
                    logger.info(f"Batch completed: {successful} successful, {failed} failed")
                else:
                    logger.debug("No new files found")
                
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("Stopping continuous processing")
                break
            except Exception as e:
                logger.error(f"Error in continuous processing: {e}")
                time.sleep(check_interval)

def main():
    """Main function for running the pipeline"""
    config = Config()
    pipeline = InvoiceProcessingPipeline(config)
    
    # Process all files in input directory
    results = pipeline.process_directory(config.pipeline.input_directory)
    
    # Print summary
    successful = len([r for r in results if r['status'] == 'success'])
    failed = len([r for r in results if r['status'] in ['failed', 'error']])
    
    print(f"\n📊 Processing Summary:")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Total: {len(results)}")
    
    # Print stats
    stats = pipeline.get_processing_stats()
    print(f"\n📈 Database Stats:")
    print(f"Total processed: {stats['total_processed']}")
    print(f"Total errors: {stats['total_errors']}")

if __name__ == "__main__":
    main()
