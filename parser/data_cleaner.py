"""
Data Cleaner - Handles HTML extraction, regex filtering, and deduplication
"""
import re
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from fuzzywuzzy import fuzz, process
from bs4 import BeautifulSoup

from config.settings import PARSER_SETTINGS
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DataCleaner:
    """Main data cleaner class for processing crawled data"""
    
    def __init__(self):
        self.seen_records = set()
        self.deduplication_cache = {}
        
    def clean_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Main method to clean and process raw crawled data"""
        logger.info(f"Starting data cleaning for {len(raw_data)} records")
        
        cleaned_data = []
        
        for record in raw_data:
            try:
                cleaned_record = self._clean_single_record(record)
                if cleaned_record:
                    # Check for duplicates
                    if not self._is_duplicate(cleaned_record):
                        cleaned_data.append(cleaned_record)
                        self._add_to_seen(cleaned_record)
                    else:
                        logger.debug(f"Skipping duplicate record: {cleaned_record.get('name', 'Unknown')}")
                        
            except Exception as e:
                logger.error(f"Error cleaning record: {str(e)}")
                continue
        
        logger.info(f"Data cleaning completed: {len(cleaned_data)} unique records")
        return cleaned_data
    
    def _clean_single_record(self, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Clean a single data record"""
        try:
            cleaned = record.copy()
            
            # Clean text fields
            text_fields = ['name', 'title', 'company', 'description', 'bio', 'content']
            for field in text_fields:
                if field in cleaned and cleaned[field]:
                    cleaned[field] = self._clean_text(cleaned[field])
            
            # Extract and clean emails
            if 'emails' in cleaned:
                cleaned['emails'] = self._clean_emails(cleaned['emails'])
            
            # Extract and clean phone numbers
            if 'phones' in cleaned:
                cleaned['phones'] = self._clean_phones(cleaned['phones'])
            
            # Extract emails from text fields if not already present
            if not cleaned.get('emails'):
                emails = []
                for field in text_fields:
                    if field in cleaned and cleaned[field]:
                        emails.extend(self._extract_emails_from_text(cleaned[field]))
                cleaned['emails'] = list(set(emails))
            
            # Extract phone numbers from text fields if not already present
            if not cleaned.get('phones'):
                phones = []
                for field in text_fields:
                    if field in cleaned and cleaned[field]:
                        phones.extend(self._extract_phones_from_text(cleaned[field]))
                cleaned['phones'] = list(set(phones))
            
            # Normalize names
            if 'name' in cleaned and cleaned['name']:
                cleaned['name'] = self._normalize_name(cleaned['name'])
            
            # Add metadata
            cleaned['cleaned_at'] = datetime.now().isoformat()
            cleaned['record_id'] = self._generate_record_id(cleaned)
            
            return cleaned
            
        except Exception as e:
            logger.error(f"Error cleaning single record: {str(e)}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters that might be artifacts
        text = re.sub(r'[^\w\s@.-]', ' ', text)
        
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _clean_emails(self, emails: List[str]) -> List[str]:
        """Clean and validate email addresses"""
        cleaned_emails = []
        
        for email in emails:
            if isinstance(email, str):
                email = email.lower().strip()
                
                # Basic email validation
                if self._is_valid_email(email):
                    cleaned_emails.append(email)
        
        return list(set(cleaned_emails))  # Remove duplicates
    
    def _clean_phones(self, phones: List[str]) -> List[str]:
        """Clean and normalize phone numbers"""
        cleaned_phones = []
        
        for phone in phones:
            if isinstance(phone, str):
                # Remove all non-digit characters except + and -
                cleaned = re.sub(r'[^\d+-]', '', phone)
                
                # Basic phone validation (at least 7 digits)
                if len(re.sub(r'[^\d]', '', cleaned)) >= 7:
                    cleaned_phones.append(cleaned)
        
        return list(set(cleaned_phones))  # Remove duplicates
    
    def _extract_emails_from_text(self, text: str) -> List[str]:
        """Extract email addresses from text using regex patterns"""
        emails = []
        
        for pattern in PARSER_SETTINGS.EMAIL_PATTERNS:
            found_emails = re.findall(pattern, text, re.IGNORECASE)
            emails.extend(found_emails)
        
        return list(set(emails))  # Remove duplicates
    
    def _extract_phones_from_text(self, text: str) -> List[str]:
        """Extract phone numbers from text using regex patterns"""
        phones = []
        
        for pattern in PARSER_SETTINGS.PHONE_PATTERNS:
            found_phones = re.findall(pattern, text)
            phones.extend(found_phones)
        
        return list(set(phones))  # Remove duplicates
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email address format"""
        # Basic email validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _normalize_name(self, name: str) -> str:
        """Normalize person names"""
        if not name:
            return ""
        
        # Remove extra whitespace
        name = ' '.join(name.split())
        
        # Title case
        name = name.title()
        
        # Remove common prefixes/suffixes
        prefixes = ['Mr.', 'Mrs.', 'Ms.', 'Dr.', 'Prof.']
        suffixes = ['Jr.', 'Sr.', 'I', 'II', 'III', 'IV']
        
        for prefix in prefixes:
            if name.startswith(prefix):
                name = name[len(prefix):].strip()
        
        for suffix in suffixes:
            if name.endswith(suffix):
                name = name[:-len(suffix)].strip()
        
        return name
    
    def _generate_record_id(self, record: Dict[str, Any]) -> str:
        """Generate a unique record ID"""
        # Use name and company for ID generation
        name = record.get('name', '')
        company = record.get('company', '')
        site = record.get('site', '')
        
        # Create a hash-like ID
        id_string = f"{name}_{company}_{site}".lower()
        id_string = re.sub(r'[^\w]', '_', id_string)
        
        return id_string
    
    def _is_duplicate(self, record: Dict[str, Any]) -> bool:
        """Check if record is a duplicate using fuzzy matching"""
        if not PARSER_SETTINGS.DEDUPLICATION_ENABLED:
            return False
        
        name = record.get('name', '')
        if not name:
            return False
        
        # Check exact match first
        if name in self.seen_records:
            return True
        
        # Check fuzzy match
        for seen_name in self.seen_records:
            similarity = fuzz.ratio(name.lower(), seen_name.lower())
            if similarity >= PARSER_SETTINGS.FUZZY_MATCH_THRESHOLD:
                logger.debug(f"Fuzzy match found: {name} ~ {seen_name} (similarity: {similarity})")
                return True
        
        return False
    
    def _add_to_seen(self, record: Dict[str, Any]):
        """Add record to seen records for deduplication"""
        name = record.get('name', '')
        if name:
            self.seen_records.add(name)
    
    def extract_contact_info(self, text: str) -> Dict[str, List[str]]:
        """Extract contact information from text"""
        emails = self._extract_emails_from_text(text)
        phones = self._extract_phones_from_text(text)
        
        return {
            'emails': emails,
            'phones': phones
        }
    
    def extract_people_names(self, text: str) -> List[str]:
        """Extract people names from text"""
        # Common name patterns
        name_patterns = [
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # First Last
            r'\b[A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+\b',  # First M. Last
            r'\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b',  # First Middle Last
        ]
        
        names = []
        for pattern in name_patterns:
            found_names = re.findall(pattern, text)
            names.extend(found_names)
        
        return list(set(names))  # Remove duplicates
    
    def extract_company_names(self, text: str) -> List[str]:
        """Extract company names from text"""
        # Common company patterns
        company_patterns = [
            r'\b[A-Z][a-zA-Z\s&]+(?:Studios?|Pictures?|Entertainment|Media|Group|Corp|Inc|LLC|Ltd)\b',
            r'\b[A-Z][a-zA-Z\s&]+(?:Film|Production|Distribution|Company)\b',
        ]
        
        companies = []
        for pattern in company_patterns:
            found_companies = re.findall(pattern, text)
            companies.extend(found_companies)
        
        return list(set(companies))  # Remove duplicates
    
    def get_cleaning_stats(self) -> Dict[str, Any]:
        """Get statistics about the cleaning process"""
        return {
            'total_seen_records': len(self.seen_records),
            'deduplication_enabled': PARSER_SETTINGS.DEDUPLICATION_ENABLED,
            'fuzzy_match_threshold': PARSER_SETTINGS.FUZZY_MATCH_THRESHOLD,
        }
    
    def reset_deduplication_cache(self):
        """Reset the deduplication cache"""
        self.seen_records.clear()
        self.deduplication_cache.clear()
        logger.info("Deduplication cache reset") 