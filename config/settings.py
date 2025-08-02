"""
Configuration settings for the Web Crawler Demo System
"""
import os
from typing import Dict, List, Any
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class CrawlerSettings:
    """Settings for the crawler module"""
    # Rate limiting
    REQUEST_DELAY: float = 2.0  # seconds between requests
    CONCURRENT_REQUESTS: int = 1
    DOWNLOAD_DELAY: float = 1.0
    
    # User agent rotation
    USER_AGENTS: List[str] = None
    
    # Respect robots.txt
    ROBOTSTXT_OBEY: bool = True
    
    # Retry settings
    RETRY_TIMES: int = 3
    RETRY_HTTP_CODES: List[int] = None
    
    # Timeout settings
    DOWNLOAD_TIMEOUT: int = 30
    REQUEST_TIMEOUT: int = 30

@dataclass
class SchedulerSettings:
    """Settings for the scheduler module"""
    # Default schedule (daily at 2 AM)
    DEFAULT_SCHEDULE: str = "0 2 * * *"
    
    # Job queue settings
    MAX_JOBS: int = 10
    JOB_TIMEOUT: int = 3600  # 1 hour
    
    # Notification settings
    ENABLE_NOTIFICATIONS: bool = True
    NOTIFICATION_EMAIL: str = ""

@dataclass
class ParserSettings:
    """Settings for the parser module"""
    # Email regex patterns
    EMAIL_PATTERNS: List[str] = None
    
    # Phone regex patterns
    PHONE_PATTERNS: List[str] = None
    
    # Deduplication settings
    FUZZY_MATCH_THRESHOLD: int = 80
    DEDUPLICATION_ENABLED: bool = True
    
    # Output settings
    OUTPUT_FORMAT: str = "json"  # json, csv, database
    OUTPUT_DIR: str = "data/output"

@dataclass
class SiteCatalog:
    """Catalog of target sites for crawling"""
    SITES: Dict[str, Dict[str, Any]] = None

# Initialize settings
def get_crawler_settings() -> CrawlerSettings:
    """Get crawler settings with defaults"""
    settings = CrawlerSettings()
    
    if settings.USER_AGENTS is None:
        settings.USER_AGENTS = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        ]
    
    if settings.RETRY_HTTP_CODES is None:
        settings.RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]
    
    return settings

def get_scheduler_settings() -> SchedulerSettings:
    """Get scheduler settings with defaults"""
    return SchedulerSettings()

def get_parser_settings() -> ParserSettings:
    """Get parser settings with defaults"""
    settings = ParserSettings()
    
    if settings.EMAIL_PATTERNS is None:
        settings.EMAIL_PATTERNS = [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        ]
    
    if settings.PHONE_PATTERNS is None:
        settings.PHONE_PATTERNS = [
            r'\+?1?\s*\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}',
            r'\+?[0-9]{1,4}[\s.-]?[0-9]{1,4}[\s.-]?[0-9]{1,4}[\s.-]?[0-9]{1,4}',
        ]
    
    return settings

def get_site_catalog() -> SiteCatalog:
    """Get site catalog with predefined targets"""
    catalog = SiteCatalog()
    
    catalog.SITES = {
        "imdb": {
            "name": "IMDb",
            "base_url": "https://www.imdb.com",
            "search_url": "https://www.imdb.com/search/name/",
            "spider_class": "IMDbSpider",
            "requires_js": False,
            "rate_limit": 3.0,
            "enabled": True,
        },
        "variety": {
            "name": "Variety",
            "base_url": "https://variety.com",
            "search_url": "https://variety.com/t/film/",
            "spider_class": "VarietySpider",
            "requires_js": True,
            "rate_limit": 5.0,
            "enabled": True,
        },
        "linkedin": {
            "name": "LinkedIn",
            "base_url": "https://www.linkedin.com",
            "search_url": "https://www.linkedin.com/search/results/people/",
            "spider_class": "LinkedInSpider",
            "requires_js": True,
            "rate_limit": 10.0,
            "enabled": False,  # Disabled by default due to terms of service
        },
        "film_festivals": {
            "name": "Film Festivals",
            "base_url": "https://www.filmfestivals.com",
            "search_url": "https://www.filmfestivals.com/directors",
            "spider_class": "FilmFestivalSpider",
            "requires_js": False,
            "rate_limit": 4.0,
            "enabled": True,
        }
    }
    
    return catalog

# Environment-specific settings
def get_database_url() -> str:
    """Get database URL from environment"""
    return os.getenv("DATABASE_URL", "sqlite:///crawler_data.db")

def get_redis_url() -> str:
    """Get Redis URL from environment"""
    return os.getenv("REDIS_URL", "redis://localhost:6379/0")

def get_log_level() -> str:
    """Get log level from environment"""
    return os.getenv("LOG_LEVEL", "INFO")

# Export settings
CRAWLER_SETTINGS = get_crawler_settings()
SCHEDULER_SETTINGS = get_scheduler_settings()
PARSER_SETTINGS = get_parser_settings()
SITE_CATALOG = get_site_catalog()
DATABASE_URL = get_database_url()
REDIS_URL = get_redis_url()
LOG_LEVEL = get_log_level() 