"""
Base Spider - Abstract base class for all site-specific spiders
"""
import time
import random
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin, urlparse
import requests
# from fake_useragent import UserAgent  # Commented out due to compatibility issues

from config.settings import CRAWLER_SETTINGS
from utils.logger import setup_logger

logger = setup_logger(__name__)

class BaseSpider(ABC):
    """Abstract base class for all spiders"""
    
    def __init__(self, site_config: Dict[str, Any], browser_manager=None, **kwargs):
        self.site_config = site_config
        self.browser_manager = browser_manager
        self.session = requests.Session()
        # self.user_agent = UserAgent()  # Commented out due to compatibility issues
        self.user_agent = None
        self.results = []
        
        # Setup session
        self._setup_session()
    
    def _setup_session(self):
        """Setup the requests session with proper headers and settings"""
        self.session.headers.update({
            'User-Agent': random.choice(CRAWLER_SETTINGS.USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Set timeout
        self.session.timeout = CRAWLER_SETTINGS.REQUEST_TIMEOUT
    
    def _get_random_user_agent(self) -> str:
        """Get a random user agent"""
        if self.user_agent:
            return self.user_agent.random
        else:
            # Fallback user agents
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            ]
            import random
            return random.choice(user_agents)
    
    def _rate_limit(self):
        """Apply rate limiting based on site configuration"""
        rate_limit = self.site_config.get("rate_limit", CRAWLER_SETTINGS.REQUEST_DELAY)
        time.sleep(rate_limit)
    
    def _make_request(self, url: str, use_browser: bool = False, **kwargs) -> Optional[str]:
        """Make a request to a URL"""
        try:
            self._rate_limit()
            
            if use_browser and self.browser_manager:
                # Use headless browser for JS-rendered pages
                logger.debug(f"Using browser for {url}")
                return self.browser_manager.get_page_content(url)
            else:
                # Use regular requests
                logger.debug(f"Making request to {url}")
                response = self.session.get(url, **kwargs)
                response.raise_for_status()
                return response.text
                
        except Exception as e:
            logger.error(f"Error making request to {url}: {str(e)}")
            return None
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and belongs to the target site"""
        try:
            parsed = urlparse(url)
            base_parsed = urlparse(self.site_config["base_url"])
            return parsed.netloc == base_parsed.netloc
        except:
            return False
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL by joining with base URL if relative"""
        if url.startswith('http'):
            return url
        return urljoin(self.site_config["base_url"], url)
    
    def _extract_links(self, html_content: str, base_url: str) -> List[str]:
        """Extract links from HTML content"""
        from bs4 import BeautifulSoup
        
        links = []
        if not html_content:
            return links
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = self._normalize_url(href)
                if self._is_valid_url(full_url):
                    links.append(full_url)
        except Exception as e:
            logger.error(f"Error extracting links: {str(e)}")
        
        return links
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text.strip()
    
    def _extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        import re
        
        emails = []
        email_patterns = [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        ]
        
        for pattern in email_patterns:
            found_emails = re.findall(pattern, text)
            emails.extend(found_emails)
        
        return list(set(emails))  # Remove duplicates
    
    def _extract_phones(self, text: str) -> List[str]:
        """Extract phone numbers from text"""
        import re
        
        phones = []
        phone_patterns = [
            r'\+?1?\s*\(?[0-9]{3}\)?[\s.-]?[0-9]{3}[\s.-]?[0-9]{4}',
            r'\+?[0-9]{1,4}[\s.-]?[0-9]{1,4}[\s.-]?[0-9]{1,4}[\s.-]?[0-9]{1,4}',
        ]
        
        for pattern in phone_patterns:
            found_phones = re.findall(pattern, text)
            phones.extend(found_phones)
        
        return list(set(phones))  # Remove duplicates
    
    def add_result(self, data: Dict[str, Any]):
        """Add a result to the spider's results"""
        # Add metadata
        data.update({
            'site': self.site_config['name'],
            'site_key': self.site_config.get('site_key', ''),
            'crawled_at': time.time(),
        })
        
        self.results.append(data)
        logger.debug(f"Added result: {data.get('name', 'Unknown')}")
    
    @abstractmethod
    def parse_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Parse a single page and extract data"""
        pass
    
    @abstractmethod
    def get_start_urls(self) -> List[str]:
        """Get the starting URLs for the spider"""
        pass
    
    def crawl(self) -> List[Dict[str, Any]]:
        """Main crawl method"""
        logger.info(f"Starting crawl for {self.site_config['name']}")
        
        start_urls = self.get_start_urls()
        visited_urls = set()
        
        for start_url in start_urls:
            try:
                # Check if we need to use browser
                use_browser = self.site_config.get("requires_js", False)
                
                # Get page content
                html_content = self._make_request(start_url, use_browser=use_browser)
                if not html_content:
                    continue
                
                # Parse the page
                page_results = self.parse_page(html_content, start_url)
                for result in page_results:
                    self.add_result(result)
                
                visited_urls.add(start_url)
                
                # Extract additional links if needed
                if len(self.results) < 10:  # Limit for demo
                    links = self._extract_links(html_content, start_url)
                    for link in links[:5]:  # Limit additional pages
                        if link not in visited_urls:
                            try:
                                link_content = self._make_request(link, use_browser=use_browser)
                                if link_content:
                                    link_results = self.parse_page(link_content, link)
                                    for result in link_results:
                                        self.add_result(result)
                                    visited_urls.add(link)
                            except Exception as e:
                                logger.warning(f"Error crawling link {link}: {str(e)}")
                
            except Exception as e:
                logger.error(f"Error crawling {start_url}: {str(e)}")
        
        logger.info(f"Crawl completed for {self.site_config['name']}: {len(self.results)} results")
        return self.results 