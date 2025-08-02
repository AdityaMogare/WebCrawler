"""
Scheduler Module - Manages crawl frequency and job execution
"""
import argparse
import logging
import schedule
import time
from datetime import datetime
from typing import List, Dict, Any
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import SCHEDULER_SETTINGS, SITE_CATALOG
from crawler.manager import CrawlerManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

class CrawlScheduler:
    """Main scheduler class for managing crawl jobs"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.crawler_manager = CrawlerManager()
        self.jobs = {}
        
    def add_job(self, site_key: str, schedule_cron: str = None, immediate: bool = False):
        """Add a crawl job for a specific site"""
        if site_key not in SITE_CATALOG.SITES:
            logger.error(f"Site {site_key} not found in catalog")
            return False
            
        site_config = SITE_CATALOG.SITES[site_key]
        if not site_config.get("enabled", True):
            logger.warning(f"Site {site_key} is disabled")
            return False
            
        job_id = f"crawl_{site_key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if immediate:
            # Run immediately
            logger.info(f"Starting immediate crawl for {site_key}")
            self._execute_crawl_job(site_key, job_id)
        else:
            # Schedule for later
            schedule_cron = schedule_cron or SCHEDULER_SETTINGS.DEFAULT_SCHEDULE
            logger.info(f"Scheduling crawl for {site_key} with cron: {schedule_cron}")
            
            self.scheduler.add_job(
                func=self._execute_crawl_job,
                trigger=CronTrigger.from_crontab(schedule_cron),
                args=[site_key, job_id],
                id=job_id,
                name=f"Crawl {site_config['name']}",
                replace_existing=True
            )
            
        self.jobs[job_id] = {
            "site_key": site_key,
            "status": "scheduled" if not immediate else "running",
            "created_at": datetime.now(),
            "schedule": schedule_cron
        }
        
        return job_id
    
    def _execute_crawl_job(self, site_key: str, job_id: str):
        """Execute a crawl job"""
        try:
            logger.info(f"Executing crawl job {job_id} for site {site_key}")
            self.jobs[job_id]["status"] = "running"
            self.jobs[job_id]["started_at"] = datetime.now()
            
            # Execute the crawl
            result = self.crawler_manager.crawl_site(site_key)
            
            self.jobs[job_id]["status"] = "completed"
            self.jobs[job_id]["completed_at"] = datetime.now()
            self.jobs[job_id]["result"] = result
            
            logger.info(f"Crawl job {job_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Error executing crawl job {job_id}: {str(e)}")
            self.jobs[job_id]["status"] = "failed"
            self.jobs[job_id]["error"] = str(e)
            self.jobs[job_id]["failed_at"] = datetime.now()
    
    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Scheduler started")
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get status of a specific job"""
        return self.jobs.get(job_id, {})
    
    def get_all_jobs(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all jobs"""
        return self.jobs
    
    def schedule_daily_crawl(self, time_str: str = "02:00"):
        """Schedule daily crawl for all enabled sites"""
        logger.info(f"Scheduling daily crawl at {time_str}")
        
        for site_key, site_config in SITE_CATALOG.SITES.items():
            if site_config.get("enabled", True):
                # Convert time string to cron format
                hour, minute = time_str.split(":")
                cron_expr = f"{minute} {hour} * * *"
                self.add_job(site_key, cron_expr)
    
    def schedule_weekly_crawl(self, day_of_week: str = "monday", time_str: str = "02:00"):
        """Schedule weekly crawl for all enabled sites"""
        logger.info(f"Scheduling weekly crawl on {day_of_week} at {time_str}")
        
        for site_key, site_config in SITE_CATALOG.SITES.items():
            if site_config.get("enabled", True):
                hour, minute = time_str.split(":")
                day_num = {"monday": 1, "tuesday": 2, "wednesday": 3, 
                          "thursday": 4, "friday": 5, "saturday": 6, "sunday": 0}[day_of_week.lower()]
                cron_expr = f"{minute} {hour} * * {day_num}"
                self.add_job(site_key, cron_expr)

def main():
    """Main entry point for the scheduler"""
    parser = argparse.ArgumentParser(description="Web Crawler Scheduler")
    parser.add_argument("--immediate", action="store_true", 
                       help="Run immediate crawl for all enabled sites")
    parser.add_argument("--schedule", action="store_true",
                       help="Start the scheduler")
    parser.add_argument("--daily", action="store_true",
                       help="Schedule daily crawls")
    parser.add_argument("--weekly", action="store_true",
                       help="Schedule weekly crawls")
    parser.add_argument("--time", default="02:00",
                       help="Time for scheduled crawls (HH:MM)")
    parser.add_argument("--day", default="monday",
                       help="Day for weekly crawls")
    parser.add_argument("--site", type=str,
                       help="Specific site to crawl")
    
    args = parser.parse_args()
    
    scheduler = CrawlScheduler()
    
    try:
        if args.immediate:
            # Run immediate crawl
            if args.site:
                scheduler.add_job(args.site, immediate=True)
            else:
                # Run all enabled sites
                for site_key, site_config in SITE_CATALOG.SITES.items():
                    if site_config.get("enabled", True):
                        scheduler.add_job(site_key, immediate=True)
                        time.sleep(5)  # Small delay between sites
        
        elif args.schedule or args.daily or args.weekly:
            # Start scheduler
            scheduler.start()
            
            if args.daily:
                scheduler.schedule_daily_crawl(args.time)
            elif args.weekly:
                scheduler.schedule_weekly_crawl(args.day, args.time)
            elif args.site:
                scheduler.add_job(args.site)
            else:
                # Schedule all enabled sites with default schedule
                for site_key, site_config in SITE_CATALOG.SITES.items():
                    if site_config.get("enabled", True):
                        scheduler.add_job(site_key)
            
            # Keep the scheduler running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutting down scheduler...")
                scheduler.stop()
        
        else:
            # Show help
            parser.print_help()
            
    except Exception as e:
        logger.error(f"Error in scheduler: {str(e)}")
        scheduler.stop()

if __name__ == "__main__":
    main() 