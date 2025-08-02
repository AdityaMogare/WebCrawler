"""
Output Manager - Handles different output formats for cleaned data
"""
import json
import csv
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd

from config.settings import PARSER_SETTINGS
from utils.logger import setup_logger

logger = setup_logger(__name__)

class OutputManager:
    """Manages output of cleaned data in various formats"""
    
    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or PARSER_SETTINGS.OUTPUT_DIR
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        """Ensure output directory exists"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def save_data(self, data: List[Dict[str, Any]], format: str = None, filename: str = None) -> str:
        """Save data in the specified format"""
        format = format or PARSER_SETTINGS.OUTPUT_FORMAT
        
        if format.lower() == 'json':
            return self._save_json(data, filename)
        elif format.lower() == 'csv':
            return self._save_csv(data, filename)
        elif format.lower() == 'database':
            return self._save_database(data)
        else:
            raise ValueError(f"Unsupported output format: {format}")
    
    def _save_json(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Save data as JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"crawled_data_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"Data saved to JSON: {filepath} ({len(data)} records)")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving JSON file: {str(e)}")
            raise
    
    def _save_csv(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Save data as CSV file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"crawled_data_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            if not data:
                logger.warning("No data to save to CSV")
                return filepath
            
            # Flatten nested data for CSV
            flattened_data = []
            for record in data:
                flattened_record = self._flatten_record(record)
                flattened_data.append(flattened_record)
            
            # Get all unique keys
            all_keys = set()
            for record in flattened_data:
                all_keys.update(record.keys())
            
            # Write CSV
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=sorted(all_keys))
                writer.writeheader()
                writer.writerows(flattened_data)
            
            logger.info(f"Data saved to CSV: {filepath} ({len(data)} records)")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving CSV file: {str(e)}")
            raise
    
    def _save_database(self, data: List[Dict[str, Any]]) -> str:
        """Save data to database (SQLite for demo)"""
        try:
            import sqlite3
            
            db_path = os.path.join(self.output_dir, "crawler_data.db")
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Create table if not exists
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS crawled_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_id TEXT UNIQUE,
                    name TEXT,
                    title TEXT,
                    company TEXT,
                    emails TEXT,
                    phones TEXT,
                    site TEXT,
                    type TEXT,
                    crawled_at TEXT,
                    cleaned_at TEXT,
                    data_json TEXT
                )
            ''')
            
            # Insert data
            for record in data:
                try:
                    cursor.execute('''
                        INSERT OR REPLACE INTO crawled_data 
                        (record_id, name, title, company, emails, phones, site, type, 
                         crawled_at, cleaned_at, data_json)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        record.get('record_id', ''),
                        record.get('name', ''),
                        record.get('title', ''),
                        record.get('company', ''),
                        json.dumps(record.get('emails', [])),
                        json.dumps(record.get('phones', [])),
                        record.get('site', ''),
                        record.get('type', ''),
                        record.get('crawled_at', ''),
                        record.get('cleaned_at', ''),
                        json.dumps(record)
                    ))
                except Exception as e:
                    logger.warning(f"Error inserting record: {str(e)}")
                    continue
            
            conn.commit()
            conn.close()
            
            logger.info(f"Data saved to database: {db_path} ({len(data)} records)")
            return db_path
            
        except Exception as e:
            logger.error(f"Error saving to database: {str(e)}")
            raise
    
    def _flatten_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten nested record for CSV output"""
        flattened = {}
        
        for key, value in record.items():
            if isinstance(value, list):
                # Convert lists to comma-separated strings
                flattened[key] = ', '.join(str(item) for item in value)
            elif isinstance(value, dict):
                # Convert dicts to JSON strings
                flattened[key] = json.dumps(value)
            else:
                flattened[key] = value
        
        return flattened
    
    def save_summary_report(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Generate and save a summary report"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"summary_report_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            summary = self._generate_summary(data)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"Summary report saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving summary report: {str(e)}")
            raise
    
    def _generate_summary(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics from data"""
        summary = {
            'total_records': len(data),
            'generated_at': datetime.now().isoformat(),
            'sites': {},
            'types': {},
            'contact_info': {
                'records_with_emails': 0,
                'records_with_phones': 0,
                'total_emails': 0,
                'total_phones': 0,
            },
            'top_companies': {},
            'top_titles': {},
        }
        
        for record in data:
            # Site statistics
            site = record.get('site', 'Unknown')
            summary['sites'][site] = summary['sites'].get(site, 0) + 1
            
            # Type statistics
            record_type = record.get('type', 'Unknown')
            summary['types'][record_type] = summary['types'].get(record_type, 0) + 1
            
            # Contact info statistics
            emails = record.get('emails', [])
            phones = record.get('phones', [])
            
            if emails:
                summary['contact_info']['records_with_emails'] += 1
                summary['contact_info']['total_emails'] += len(emails)
            
            if phones:
                summary['contact_info']['records_with_phones'] += 1
                summary['contact_info']['total_phones'] += len(phones)
            
            # Company statistics
            company = record.get('company', '')
            if company:
                summary['top_companies'][company] = summary['top_companies'].get(company, 0) + 1
            
            # Title statistics
            title = record.get('title', '')
            if title:
                summary['top_titles'][title] = summary['top_titles'].get(title, 0) + 1
        
        # Sort top companies and titles
        summary['top_companies'] = dict(sorted(
            summary['top_companies'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10])
        
        summary['top_titles'] = dict(sorted(
            summary['top_titles'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10])
        
        return summary
    
    def export_to_excel(self, data: List[Dict[str, Any]], filename: str = None) -> str:
        """Export data to Excel file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"crawled_data_{timestamp}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            # Flatten data for Excel
            flattened_data = []
            for record in data:
                flattened_record = self._flatten_record(record)
                flattened_data.append(flattened_record)
            
            # Create DataFrame and save to Excel
            df = pd.DataFrame(flattened_data)
            df.to_excel(filepath, index=False, engine='openpyxl')
            
            logger.info(f"Data exported to Excel: {filepath} ({len(data)} records)")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {str(e)}")
            raise
    
    def get_output_files(self) -> List[str]:
        """Get list of output files"""
        try:
            files = []
            for filename in os.listdir(self.output_dir):
                filepath = os.path.join(self.output_dir, filename)
                if os.path.isfile(filepath):
                    files.append(filepath)
            return sorted(files)
        except Exception as e:
            logger.error(f"Error listing output files: {str(e)}")
            return [] 