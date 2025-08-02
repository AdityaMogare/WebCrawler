"""
Crawler Manager - Coordinates different spiders and handles site-specific crawling
"""
import importlib
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from config.settings import SITE_CATALOG, CRAWLER_SETTINGS
from crawler.base_spider import BaseSpider
from crawler.browser_manager import BrowserManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

class CrawlerManager:
    """Main crawler manager that coordinates different spiders"""
    
    def __init__(self):
        self.browser_manager = BrowserManager()
        self.spiders = {}
        self._load_spiders()
    
    def _load_spiders(self):
        """Load all available spiders"""
        try:
            # Import spider modules
            from crawler.spiders.imdb_spider import IMDbSpider
            from crawler.spiders.variety_spider import VarietySpider
            from crawler.spiders.linkedin_spider import LinkedInSpider
            from crawler.spiders.film_festival_spider import FilmFestivalSpider
            
            self.spiders = {
                "imdb": IMDbSpider,
                "variety": VarietySpider,
                "linkedin": LinkedInSpider,
                "film_festivals": FilmFestivalSpider,
            }
            
            logger.info(f"Loaded {len(self.spiders)} spiders")
            
        except ImportError as e:
            logger.warning(f"Could not load all spiders: {e}")
    
    def crawl_site(self, site_key: str, **kwargs) -> Dict[str, Any]:
        """Crawl a specific site"""
        if site_key not in SITE_CATALOG.SITES:
            raise ValueError(f"Site {site_key} not found in catalog")
        
        site_config = SITE_CATALOG.SITES[site_key]
        if not site_config.get("enabled", True):
            raise ValueError(f"Site {site_key} is disabled")
        
        logger.info(f"Starting crawl for {site_config['name']}")
        
        # Get spider class
        spider_class = self.spiders.get(site_key)
        if not spider_class:
            raise ValueError(f"No spider found for site {site_key}")
        
        # Create spider instance
        spider = spider_class(
            site_config=site_config,
            browser_manager=self.browser_manager,
            **kwargs
        )
        
        # Execute crawl
        start_time = datetime.now()
        try:
            results = spider.crawl()
            end_time = datetime.now()
            
            crawl_result = {
                "site_key": site_key,
                "site_name": site_config["name"],
                "start_time": start_time,
                "end_time": end_time,
                "duration": (end_time - start_time).total_seconds(),
                "results_count": len(results),
                "results": results,
                "status": "success"
            }
            
            logger.info(f"Crawl completed for {site_config['name']}: {len(results)} results")
            return crawl_result
            
        except Exception as e:
            end_time = datetime.now()
            logger.error(f"Error crawling {site_config['name']}: {str(e)}")
            
            return {
                "site_key": site_key,
                "site_name": site_config["name"],
                "start_time": start_time,
                "end_time": end_time,
                "duration": (end_time - start_time).total_seconds(),
                "error": str(e),
                "status": "failed"
            }
    
    def crawl_all_sites(self) -> Dict[str, Dict[str, Any]]:
        """Crawl all enabled sites"""
        results = {}
        
        for site_key, site_config in SITE_CATALOG.SITES.items():
            if site_config.get("enabled", True):
                try:
                    results[site_key] = self.crawl_site(site_key)
                except Exception as e:
                    logger.error(f"Failed to crawl {site_key}: {str(e)}")
                    results[site_key] = {"error": str(e), "status": "failed"}
        
        return results
    
    def get_site_status(self, site_key: str) -> Dict[str, Any]:
        """Get status information for a specific site"""
        if site_key not in SITE_CATALOG.SITES:
            return {"error": "Site not found"}
        
        site_config = SITE_CATALOG.SITES[site_key]
        return {
            "site_key": site_key,
            "name": site_config["name"],
            "base_url": site_config["base_url"],
            "enabled": site_config.get("enabled", True),
            "requires_js": site_config.get("requires_js", False),
            "rate_limit": site_config.get("rate_limit", 1.0),
            "spider_available": site_key in self.spiders
        }
    
    def get_all_sites_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status for all sites"""
        return {site_key: self.get_site_status(site_key) 
                for site_key in SITE_CATALOG.SITES.keys()}
    
    def cleanup(self):
        """Cleanup resources"""
        self.browser_manager.cleanup()
        logger.info("Crawler manager cleanup completed") 