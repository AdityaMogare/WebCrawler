#!/usr/bin/env python3
"""
Simple Demo Script for Web Crawler System
"""
import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawler.manager import CrawlerManager
from parser.data_cleaner import DataCleaner
from parser.output_manager import OutputManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

def run_simple_demo():
    """Run a simple demo of the web crawler system"""
    print("="*60)
    print("WEB CRAWLER DEMO - Simple Version")
    print("="*60)
    
    try:
        # Initialize components
        print("\n1. Initializing components...")
        crawler_manager = CrawlerManager()
        data_cleaner = DataCleaner()
        output_manager = OutputManager()
        
        # Show available sites
        print("\n2. Available sites:")
        sites_status = crawler_manager.get_all_sites_status()
        for site_key, status in sites_status.items():
            enabled = "✓" if status.get('enabled') else "✗"
            print(f"   {site_key}: {status.get('name', 'Unknown')} - Enabled: {enabled}")
        
        # Crawl a single site (IMDb for demo)
        print("\n3. Crawling IMDb...")
        result = crawler_manager.crawl_site("imdb")
        
        if result.get("status") == "success":
            results = result.get("results", [])
            print(f"   Found {len(results)} results")
            
            # Show sample results
            if results:
                print("\n4. Sample results:")
                for i, record in enumerate(results[:3]):  # Show first 3
                    print(f"   {i+1}. {record.get('name', 'Unknown')} - {record.get('profession', 'Unknown')}")
            
            # Clean data
            print("\n5. Cleaning data...")
            cleaned_data = data_cleaner.clean_data(results)
            print(f"   Cleaned {len(cleaned_data)} unique records")
            
            # Save results
            print("\n6. Saving results...")
            output_file = output_manager.save_data(cleaned_data, "json")
            print(f"   Saved to: {output_file}")
            
            # Generate summary
            print("\n7. Generating summary...")
            summary_file = output_manager.save_summary_report(cleaned_data)
            print(f"   Summary: {summary_file}")
            
            print("\n" + "="*60)
            print("DEMO COMPLETED SUCCESSFULLY!")
            print("="*60)
            
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"\nError in demo: {str(e)}")
        logger.error(f"Demo failed: {str(e)}")

def run_multi_site_demo():
    """Run a demo with multiple sites"""
    print("="*60)
    print("WEB CRAWLER DEMO - Multi-Site Version")
    print("="*60)
    
    try:
        # Initialize components
        print("\n1. Initializing components...")
        crawler_manager = CrawlerManager()
        data_cleaner = DataCleaner()
        output_manager = OutputManager()
        
        # Crawl multiple sites
        sites = ["imdb", "variety", "film_festivals"]
        all_results = []
        
        for site in sites:
            print(f"\n2. Crawling {site}...")
            try:
                result = crawler_manager.crawl_site(site)
                if result.get("status") == "success":
                    results = result.get("results", [])
                    all_results.extend(results)
                    print(f"   Found {len(results)} results")
                else:
                    print(f"   Error: {result.get('error', 'Unknown error')}")
            except Exception as e:
                print(f"   Error crawling {site}: {str(e)}")
        
        if all_results:
            # Clean data
            print(f"\n3. Cleaning {len(all_results)} total results...")
            cleaned_data = data_cleaner.clean_data(all_results)
            print(f"   Cleaned to {len(cleaned_data)} unique records")
            
            # Save in multiple formats
            print("\n4. Saving in multiple formats...")
            json_file = output_manager.save_data(cleaned_data, "json")
            csv_file = output_manager.save_data(cleaned_data, "csv")
            excel_file = output_manager.export_to_excel(cleaned_data)
            
            print(f"   JSON: {json_file}")
            print(f"   CSV: {csv_file}")
            print(f"   Excel: {excel_file}")
            
            # Generate summary
            print("\n5. Generating summary...")
            summary_file = output_manager.save_summary_report(cleaned_data)
            print(f"   Summary: {summary_file}")
            
            print("\n" + "="*60)
            print("MULTI-SITE DEMO COMPLETED!")
            print("="*60)
        
    except Exception as e:
        print(f"\nError in multi-site demo: {str(e)}")
        logger.error(f"Multi-site demo failed: {str(e)}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Web Crawler Demo Script")
    parser.add_argument("--simple", action="store_true", help="Run simple single-site demo")
    parser.add_argument("--multi", action="store_true", help="Run multi-site demo")
    
    args = parser.parse_args()
    
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data/output", exist_ok=True)
    
    if args.multi:
        run_multi_site_demo()
    else:
        run_simple_demo() 