"""
Database integration for storing processed invoice data
"""
import json
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
import sqlite3
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class InvoiceDatabase:
    """Database handler for invoice processing results"""
    
    def __init__(self, db_path: str = "invoice_processing.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create processed_invoices table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS processed_invoices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    vendor_type TEXT NOT NULL,
                    processing_status TEXT NOT NULL,
                    job_id TEXT,
                    duration REAL,
                    credits_used REAL,
                    raw_data TEXT,
                    extracted_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create processing_errors table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS processing_errors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    error_type TEXT NOT NULL,
                    error_message TEXT NOT NULL,
                    stack_trace TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create vendor_configs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vendor_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vendor_name TEXT UNIQUE NOT NULL,
                    config_json TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
    
    @contextmanager
    def get_connection(self):
        """Get database connection with proper cleanup"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def save_processed_invoice(self, 
                             file_name: str, 
                             file_path: str, 
                             vendor_type: str,
                             processing_status: str,
                             job_id: Optional[str] = None,
                             duration: Optional[float] = None,
                             credits_used: Optional[float] = None,
                             raw_data: Optional[Dict[str, Any]] = None,
                             extracted_data: Optional[Dict[str, Any]] = None) -> int:
        """Save processed invoice data to database"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO processed_invoices 
                (file_name, file_path, vendor_type, processing_status, job_id, 
                 duration, credits_used, raw_data, extracted_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                file_name,
                file_path,
                vendor_type,
                processing_status,
                job_id,
                duration,
                credits_used,
                json.dumps(raw_data) if raw_data else None,
                json.dumps(extracted_data) if extracted_data else None
            ))
            
            conn.commit()
            return cursor.lastrowid
    
    def save_processing_error(self, 
                            file_name: str, 
                            file_path: str, 
                            error_type: str, 
                            error_message: str,
                            stack_trace: Optional[str] = None) -> int:
        """Save processing error to database"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO processing_errors 
                (file_name, file_path, error_type, error_message, stack_trace)
                VALUES (?, ?, ?, ?, ?)
            """, (file_name, file_path, error_type, error_message, stack_trace))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_processed_invoices(self, 
                             vendor_type: Optional[str] = None,
                             status: Optional[str] = None,
                             limit: int = 100) -> List[Dict[str, Any]]:
        """Get processed invoices with optional filters"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM processed_invoices WHERE 1=1"
            params = []
            
            if vendor_type:
                query += " AND vendor_type = ?"
                params.append(vendor_type)
            
            if status:
                query += " AND processing_status = ?"
                params.append(status)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
    
    def get_processing_errors(self, 
                            vendor_type: Optional[str] = None,
                            limit: int = 100) -> List[Dict[str, Any]]:
        """Get processing errors with optional filters"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = """
                SELECT e.*, p.vendor_type 
                FROM processing_errors e
                LEFT JOIN processed_invoices p ON e.file_name = p.file_name
                WHERE 1=1
            """
            params = []
            
            if vendor_type:
                query += " AND p.vendor_type = ?"
                params.append(vendor_type)
            
            query += " ORDER BY e.created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
    
    def update_processing_status(self, 
                               file_name: str, 
                               status: str,
                               job_id: Optional[str] = None,
                               duration: Optional[float] = None,
                               credits_used: Optional[float] = None) -> bool:
        """Update processing status for a file"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            update_fields = ["processing_status = ?", "updated_at = CURRENT_TIMESTAMP"]
            params = [status]
            
            if job_id:
                update_fields.append("job_id = ?")
                params.append(job_id)
            
            if duration is not None:
                update_fields.append("duration = ?")
                params.append(duration)
            
            if credits_used is not None:
                update_fields.append("credits_used = ?")
                params.append(credits_used)
            
            params.append(file_name)
            
            cursor.execute(f"""
                UPDATE processed_invoices 
                SET {', '.join(update_fields)}
                WHERE file_name = ?
            """, params)
            
            conn.commit()
            return cursor.rowcount > 0
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total processed
            cursor.execute("SELECT COUNT(*) as total FROM processed_invoices")
            total_processed = cursor.fetchone()['total']
            
            # By status
            cursor.execute("""
                SELECT processing_status, COUNT(*) as count 
                FROM processed_invoices 
                GROUP BY processing_status
            """)
            status_counts = {row['processing_status']: row['count'] for row in cursor.fetchall()}
            
            # By vendor
            cursor.execute("""
                SELECT vendor_type, COUNT(*) as count 
                FROM processed_invoices 
                GROUP BY vendor_type
            """)
            vendor_counts = {row['vendor_type']: row['count'] for row in cursor.fetchall()}
            
            # Total errors
            cursor.execute("SELECT COUNT(*) as total FROM processing_errors")
            total_errors = cursor.fetchone()['total']
            
            return {
                'total_processed': total_processed,
                'status_breakdown': status_counts,
                'vendor_breakdown': vendor_counts,
                'total_errors': total_errors
            }

