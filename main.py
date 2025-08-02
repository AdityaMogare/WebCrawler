"""
Main Web Crawler Demo Application
"""
import argparse
import os
import sys
from datetime import datetime

from scheduler.main import CrawlScheduler
from crawler.manager import CrawlerManager
from parser.data_cleaner import DataCleaner
from parser.output_manager import OutputManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

class WebCrawlerDemo:
    """Main demo application for the web crawler system"""
    
    def __init__(self):
        self.scheduler = CrawlScheduler()
        self.crawler_manager = CrawlerManager()
        self.data_cleaner = DataCleaner()
        self.output_manager = OutputManager()
        
    def run_demo(self, sites: list = None, output_format: str = "json"):
        """Run a complete demo of the web crawler system"""
        logger.info("Starting Web Crawler Demo")
        
        try:
            # Step 1: Crawl data
            logger.info("Step 1: Crawling data from sites...")
            crawl_results = self._crawl_sites(sites)
            
            # Step 2: Extract and combine all results
            logger.info("Step 2: Extracting and combining results...")
            all_results = self._extract_results(crawl_results)
            
            # Step 3: Clean and deduplicate data
            logger.info("Step 3: Cleaning and deduplicating data...")
            cleaned_data = self.data_cleaner.clean_data(all_results)
            
            # Step 4: Save results
            logger.info("Step 4: Saving results...")
            output_files = self._save_results(cleaned_data, output_format)
            
            # Step 5: Generate summary
            logger.info("Step 5: Generating summary report...")
            summary_file = self.output_manager.save_summary_report(cleaned_data)
            
            # Print results
            self._print_results(cleaned_data, output_files, summary_file)
            
            logger.info("Web Crawler Demo completed successfully!")
            return cleaned_data
            
        except Exception as e:
            logger.error(f"Error in demo: {str(e)}")
            raise
    
    def _crawl_sites(self, sites: list = None):
        """Crawl specified sites or all enabled sites"""
        if sites:
            # Crawl specific sites
            results = {}
            for site in sites:
                try:
                    results[site] = self.crawler_manager.crawl_site(site)
                except Exception as e:
                    logger.error(f"Error crawling {site}: {str(e)}")
                    results[site] = {"error": str(e), "status": "failed"}
        else:
            # Crawl all enabled sites
            results = self.crawler_manager.crawl_all_sites()
        
        return results
    
    def _extract_results(self, crawl_results: dict):
        """Extract all results from crawl results"""
        all_results = []
        
        for site_key, result in crawl_results.items():
            if result.get("status") == "success":
                results = result.get("results", [])
                all_results.extend(results)
                logger.info(f"Extracted {len(results)} results from {site_key}")
            else:
                logger.warning(f"No results from {site_key}: {result.get('error', 'Unknown error')}")
        
        return all_results
    
    def _save_results(self, data: list, output_format: str):
        """Save results in multiple formats"""
        output_files = []
        
        # Save in specified format
        try:
            file_path = self.output_manager.save_data(data, output_format)
            output_files.append(file_path)
        except Exception as e:
            logger.error(f"Error saving {output_format}: {str(e)}")
        
        # Also save as JSON for backup
        if output_format.lower() != "json":
            try:
                json_file = self.output_manager.save_data(data, "json")
                output_files.append(json_file)
            except Exception as e:
                logger.error(f"Error saving JSON backup: {str(e)}")
        
        # Export to Excel if pandas is available
        try:
            excel_file = self.output_manager.export_to_excel(data)
            output_files.append(excel_file)
        except Exception as e:
            logger.warning(f"Could not export to Excel: {str(e)}")
        
        return output_files
    
    def _print_results(self, data: list, output_files: list, summary_file: str):
        """Print results summary"""
        print("\n" + "="*60)
        print("WEB CRAWLER DEMO RESULTS")
        print("="*60)
        
        print(f"\nTotal Records: {len(data)}")
        
        # Site breakdown
        sites = {}
        for record in data:
            site = record.get('site', 'Unknown')
            sites[site] = sites.get(site, 0) + 1
        
        print(f"\nRecords by Site:")
        for site, count in sites.items():
            print(f"  {site}: {count}")
        
        # Contact info summary
        records_with_emails = sum(1 for r in data if r.get('emails'))
        records_with_phones = sum(1 for r in data if r.get('phones'))
        
        print(f"\nContact Information:")
        print(f"  Records with emails: {records_with_emails}")
        print(f"  Records with phones: {records_with_phones}")
        
        # Output files
        print(f"\nOutput Files:")
        for file_path in output_files:
            print(f"  {file_path}")
        
        print(f"\nSummary Report: {summary_file}")
        print("="*60)
    
    def run_scheduler_demo(self):
        """Run a demo of the scheduler functionality"""
        logger.info("Starting Scheduler Demo")
        
        try:
            # Start scheduler
            self.scheduler.start()
            
            # Schedule some demo jobs
            self.scheduler.schedule_daily_crawl("14:30")  # 2:30 PM
            self.scheduler.schedule_weekly_crawl("monday", "09:00")  # Monday 9 AM
            
            # Add immediate job for demo
            self.scheduler.add_job("imdb", immediate=True)
            
            logger.info("Scheduler demo jobs added. Check scheduler status for details.")
            
            # Get job status
            jobs = self.scheduler.get_all_jobs()
            print(f"\nScheduled Jobs: {len(jobs)}")
            for job_id, job_info in jobs.items():
                print(f"  {job_id}: {job_info.get('status', 'unknown')}")
            
        except Exception as e:
            logger.error(f"Error in scheduler demo: {str(e)}")
            raise
        finally:
            self.scheduler.stop()
    
    def show_system_status(self):
        """Show the status of all system components"""
        print("\n" + "="*60)
        print("WEB CRAWLER SYSTEM STATUS")
        print("="*60)
        
        # Site status
        print("\nSite Status:")
        sites_status = self.crawler_manager.get_all_sites_status()
        for site_key, status in sites_status.items():
            enabled = "✓" if status.get('enabled') else "✗"
            spider = "✓" if status.get('spider_available') else "✗"
            print(f"  {site_key}: Enabled={enabled}, Spider={spider}")
        
        # Parser settings
        print(f"\nParser Settings:")
        print(f"  Deduplication: {'Enabled' if self.data_cleaner.seen_records else 'Disabled'}")
        print(f"  Fuzzy Match Threshold: {self.data_cleaner.get_cleaning_stats().get('fuzzy_match_threshold', 'N/A')}")
        
        # Output settings
        print(f"\nOutput Settings:")
        print(f"  Output Directory: {self.output_manager.output_dir}")
        print(f"  Default Format: {self.output_manager.save_data.__defaults__[0] if self.output_manager.save_data.__defaults__ else 'N/A'}")
        
        print("="*60)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Web Crawler Demo System")
    parser.add_argument("--demo", action="store_true", help="Run complete demo")
    parser.add_argument("--scheduler", action="store_true", help="Run scheduler demo")
    parser.add_argument("--status", action="store_true", help="Show system status")
    parser.add_argument("--sites", nargs="+", help="Specific sites to crawl")
    parser.add_argument("--format", default="json", choices=["json", "csv", "database"], 
                       help="Output format")
    parser.add_argument("--immediate", action="store_true", help="Run immediate crawl")
    
    args = parser.parse_args()
    
    # Create logs directory
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data/output", exist_ok=True)
    
    demo = WebCrawlerDemo()
    
    try:
        if args.status:
            demo.show_system_status()
        elif args.scheduler:
            demo.run_scheduler_demo()
        elif args.immediate:
            # Run immediate crawl
            sites = args.sites or ["imdb", "variety"]  # Default sites for demo
            demo.run_demo(sites, args.format)
        elif args.demo or not any([args.status, args.scheduler, args.immediate]):
            # Run full demo
            demo.run_demo(args.sites, args.format)
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        logger.info("Demo interrupted by user")
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 