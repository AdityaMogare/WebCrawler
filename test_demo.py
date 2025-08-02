#!/usr/bin/env python3
"""
Test Demo for Web Crawler System with Mock Data
"""
import os
import sys
import json
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parser.data_cleaner import DataCleaner
from parser.output_manager import OutputManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

def create_mock_data():
    """Create mock data for testing the system"""
    mock_data = [
        {
            "name": "Christopher Nolan",
            "profession": "Film Director",
            "company": "Syncopy Films",
            "emails": ["chris@syncopy.com", "nolan@example.com"],
            "phones": ["+1-555-0123", "+44-20-7946-0958"],
            "site": "IMDb",
            "type": "person",
            "crawled_at": datetime.now().isoformat(),
            "known_for": ["Inception", "The Dark Knight", "Interstellar"]
        },
        {
            "name": "Christopher Nolan",  # Duplicate for testing deduplication
            "profession": "Director",
            "company": "Syncopy Films",
            "emails": ["chris@syncopy.com"],
            "phones": ["+1-555-0123"],
            "site": "Variety",
            "type": "person",
            "crawled_at": datetime.now().isoformat(),
            "known_for": ["Inception", "The Dark Knight"]
        },
        {
            "name": "Greta Gerwig",
            "profession": "Film Director",
            "company": "A24",
            "emails": ["greta@a24.com", "gerwig@example.com"],
            "phones": ["+1-555-0456"],
            "site": "IMDb",
            "type": "person",
            "crawled_at": datetime.now().isoformat(),
            "known_for": ["Lady Bird", "Little Women", "Barbie"]
        },
        {
            "name": "Denis Villeneuve",
            "profession": "Film Director",
            "company": "Legendary Pictures",
            "emails": ["denis@legendary.com"],
            "phones": ["+1-555-0789"],
            "site": "Film Festivals",
            "type": "director",
            "crawled_at": datetime.now().isoformat(),
            "films": ["Dune", "Arrival", "Blade Runner 2049"]
        },
        {
            "name": "Ari Aster",
            "profession": "Film Director",
            "company": "A24",
            "emails": ["ari@a24.com"],
            "phones": ["+1-555-0321"],
            "site": "Variety",
            "type": "executive",
            "crawled_at": datetime.now().isoformat(),
            "description": "Director known for horror films like Hereditary and Midsommar"
        },
        {
            "title": "New Film Project Announced",
            "author": "John Smith",
            "date": "2024-01-15",
            "content": "A new film project has been announced by Warner Bros. Studios. Contact us at info@warnerbros.com or call +1-555-9999 for more information.",
            "emails": ["info@warnerbros.com"],
            "phones": ["+1-555-9999"],
            "companies": ["Warner Bros. Studios"],
            "people": ["John Smith"],
            "site": "Variety",
            "type": "article",
            "crawled_at": datetime.now().isoformat()
        },
        {
            "festival_name": "Sundance Film Festival",
            "location": "Park City, Utah",
            "dates": "January 18-28, 2024",
            "description": "Contact festival organizers at info@sundance.org or +1-555-8888",
            "emails": ["info@sundance.org"],
            "phones": ["+1-555-8888"],
            "site": "Film Festivals",
            "type": "festival",
            "crawled_at": datetime.now().isoformat()
        }
    ]
    
    return mock_data

def test_data_cleaning():
    """Test the data cleaning functionality"""
    print("="*60)
    print("TESTING DATA CLEANING")
    print("="*60)
    
    # Create mock data
    mock_data = create_mock_data()
    print(f"\n1. Created {len(mock_data)} mock records")
    
    # Initialize data cleaner
    data_cleaner = DataCleaner()
    
    # Clean data
    print("\n2. Cleaning data...")
    cleaned_data = data_cleaner.clean_data(mock_data)
    print(f"   Original records: {len(mock_data)}")
    print(f"   Cleaned records: {len(cleaned_data)}")
    
    # Show deduplication results
    duplicates_removed = len(mock_data) - len(cleaned_data)
    print(f"   Duplicates removed: {duplicates_removed}")
    
    # Show sample cleaned records
    print("\n3. Sample cleaned records:")
    for i, record in enumerate(cleaned_data[:3]):
        print(f"   {i+1}. {record.get('name', record.get('title', 'Unknown'))}")
        print(f"      Emails: {record.get('emails', [])}")
        print(f"      Phones: {record.get('phones', [])}")
    
    return cleaned_data

def test_output_formats(cleaned_data):
    """Test different output formats"""
    print("\n" + "="*60)
    print("TESTING OUTPUT FORMATS")
    print("="*60)
    
    # Initialize output manager
    output_manager = OutputManager()
    
    # Test JSON output
    print("\n1. Testing JSON output...")
    json_file = output_manager.save_data(cleaned_data, "json")
    print(f"   Saved to: {json_file}")
    
    # Test CSV output
    print("\n2. Testing CSV output...")
    csv_file = output_manager.save_data(cleaned_data, "csv")
    print(f"   Saved to: {csv_file}")
    
    # Test database output
    print("\n3. Testing database output...")
    try:
        db_file = output_manager.save_data(cleaned_data, "database")
        print(f"   Saved to: {db_file}")
    except Exception as e:
        print(f"   Database error: {str(e)}")
    
    # Test Excel output
    print("\n4. Testing Excel output...")
    try:
        excel_file = output_manager.export_to_excel(cleaned_data)
        print(f"   Saved to: {excel_file}")
    except Exception as e:
        print(f"   Excel error: {str(e)}")
    
    return [json_file, csv_file]

def test_summary_generation(cleaned_data):
    """Test summary report generation"""
    print("\n" + "="*60)
    print("TESTING SUMMARY GENERATION")
    print("="*60)
    
    # Initialize output manager
    output_manager = OutputManager()
    
    # Generate summary
    print("\n1. Generating summary report...")
    summary_file = output_manager.save_summary_report(cleaned_data)
    print(f"   Saved to: {summary_file}")
    
    # Load and display summary
    try:
        with open(summary_file, 'r') as f:
            summary = json.load(f)
        
        print("\n2. Summary statistics:")
        print(f"   Total records: {summary.get('total_records', 0)}")
        print(f"   Records with emails: {summary.get('contact_info', {}).get('records_with_emails', 0)}")
        print(f"   Records with phones: {summary.get('contact_info', {}).get('records_with_phones', 0)}")
        
        print(f"\n3. Records by site:")
        for site, count in summary.get('sites', {}).items():
            print(f"   {site}: {count}")
        
        print(f"\n4. Records by type:")
        for type_name, count in summary.get('types', {}).items():
            print(f"   {type_name}: {count}")
        
        print(f"\n5. Top companies:")
        for company, count in list(summary.get('top_companies', {}).items())[:3]:
            print(f"   {company}: {count}")
        
    except Exception as e:
        print(f"   Error reading summary: {str(e)}")
    
    return summary_file

def test_contact_extraction():
    """Test contact information extraction"""
    print("\n" + "="*60)
    print("TESTING CONTACT EXTRACTION")
    print("="*60)
    
    # Initialize data cleaner
    data_cleaner = DataCleaner()
    
    # Test text with contact information
    test_text = """
    Contact John Smith at john.smith@example.com or call +1-555-1234.
    For more information, email info@company.com or phone +44-20-7946-0958.
    """
    
    print("\n1. Extracting contact info from text...")
    print(f"   Test text: {test_text.strip()}")
    
    # Extract contacts
    contacts = data_cleaner.extract_contact_info(test_text)
    print(f"\n2. Extracted contacts:")
    print(f"   Emails: {contacts.get('emails', [])}")
    print(f"   Phones: {contacts.get('phones', [])}")
    
    # Extract names
    names = data_cleaner.extract_people_names(test_text)
    print(f"\n3. Extracted names:")
    print(f"   Names: {names}")
    
    # Extract companies
    companies = data_cleaner.extract_company_names(test_text)
    print(f"\n4. Extracted companies:")
    print(f"   Companies: {companies}")

def run_complete_test():
    """Run complete test suite"""
    print("="*60)
    print("WEB CRAWLER SYSTEM - COMPLETE TEST SUITE")
    print("="*60)
    
    try:
        # Create necessary directories
        os.makedirs("logs", exist_ok=True)
        os.makedirs("data/output", exist_ok=True)
        
        # Test data cleaning
        cleaned_data = test_data_cleaning()
        
        # Test output formats
        output_files = test_output_formats(cleaned_data)
        
        # Test summary generation
        summary_file = test_summary_generation(cleaned_data)
        
        # Test contact extraction
        test_contact_extraction()
        
        # Final summary
        print("\n" + "="*60)
        print("TEST SUITE COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"\nGenerated files:")
        for file_path in output_files:
            print(f"  {file_path}")
        print(f"  {summary_file}")
        print("="*60)
        
    except Exception as e:
        print(f"\nError in test suite: {str(e)}")
        logger.error(f"Test suite failed: {str(e)}")

if __name__ == "__main__":
    run_complete_test() 