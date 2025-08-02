"""
LinkedIn Spider - Scrapes professional profiles from LinkedIn
NOTE: This spider is disabled by default due to LinkedIn's terms of service
"""
from typing import Dict, List, Any
from bs4 import BeautifulSoup
import re

from crawler.base_spider import BaseSpider
from utils.logger import setup_logger

logger = setup_logger(__name__)

class LinkedInSpider(BaseSpider):
    """Spider for scraping LinkedIn professional profiles"""
    
    def get_start_urls(self) -> List[str]:
        """Get starting URLs for LinkedIn crawling"""
        # Note: These URLs are examples and may not work due to LinkedIn's restrictions
        return [
            "https://www.linkedin.com/search/results/people/?keywords=film%20director&origin=GLOBAL_SEARCH_HEADER",
            "https://www.linkedin.com/search/results/people/?keywords=film%20producer&origin=GLOBAL_SEARCH_HEADER",
            "https://www.linkedin.com/search/results/people/?keywords=entertainment%20executive&origin=GLOBAL_SEARCH_HEADER",
        ]
    
    def parse_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Parse LinkedIn page and extract professional data"""
        results = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Check if this is a search results page
            if "search/results/people" in url:
                results.extend(self._parse_search_results_page(soup, url))
            # Check if this is a profile page
            elif "/in/" in url:
                results.extend(self._parse_profile_page(soup, url))
            
        except Exception as e:
            logger.error(f"Error parsing LinkedIn page {url}: {str(e)}")
        
        return results
    
    def _parse_search_results_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse LinkedIn search results page"""
        results = []
        
        try:
            # Find profile result items
            profile_items = soup.find_all('div', class_='search-result__info')
            
            for item in profile_items:
                try:
                    # Extract name
                    name_elem = item.find('a', class_='search-result__result-link')
                    name = ""
                    profile_url = ""
                    if name_elem:
                        name = self._clean_text(name_elem.get_text())
                        profile_url = self._normalize_url(name_elem.get('href', ''))
                    
                    # Extract title
                    title_elem = item.find('p', class_='search-result__truncate')
                    title = ""
                    if title_elem:
                        title = self._clean_text(title_elem.get_text())
                    
                    # Extract company
                    company_elem = item.find('p', class_='search-result__company')
                    company = ""
                    if company_elem:
                        company = self._clean_text(company_elem.get_text())
                    
                    # Extract location
                    location_elem = item.find('p', class_='search-result__location')
                    location = ""
                    if location_elem:
                        location = self._clean_text(location_elem.get_text())
                    
                    if name:  # Only add if we have a name
                        result = {
                            'name': name,
                            'title': title,
                            'company': company,
                            'location': location,
                            'profile_url': profile_url,
                            'source_url': url,
                            'type': 'profile_search_result'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing profile item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing search results page: {str(e)}")
        
        return results
    
    def _parse_profile_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse individual LinkedIn profile page"""
        results = []
        
        try:
            # Extract name
            name_elem = soup.find('h1', class_='pv-top-card-section__name')
            name = ""
            if name_elem:
                name = self._clean_text(name_elem.get_text())
            
            # Extract title
            title_elem = soup.find('h2', class_='pv-top-card-section__headline')
            title = ""
            if title_elem:
                title = self._clean_text(title_elem.get_text())
            
            # Extract company
            company_elem = soup.find('h3', class_='pv-top-card-section__company')
            company = ""
            if company_elem:
                company = self._clean_text(company_elem.get_text())
            
            # Extract location
            location_elem = soup.find('h3', class_='pv-top-card-section__location')
            location = ""
            if location_elem:
                location = self._clean_text(location_elem.get_text())
            
            # Extract about section
            about_elem = soup.find('section', class_='pv-about-section')
            about = ""
            if about_elem:
                about = self._clean_text(about_elem.get_text())
            
            # Extract experience
            experience_items = soup.find_all('section', class_='experience-section')
            experience = []
            for item in experience_items:
                try:
                    exp_title_elem = item.find('h3', class_='pv-entity__name')
                    exp_company_elem = item.find('p', class_='pv-entity__company-name')
                    
                    exp_title = ""
                    exp_company = ""
                    
                    if exp_title_elem:
                        exp_title = self._clean_text(exp_title_elem.get_text())
                    if exp_company_elem:
                        exp_company = self._clean_text(exp_company_elem.get_text())
                    
                    if exp_title or exp_company:
                        experience.append({
                            'title': exp_title,
                            'company': exp_company
                        })
                        
                except Exception as e:
                    logger.warning(f"Error parsing experience item: {str(e)}")
                    continue
            
            # Extract contact info from about section
            emails = self._extract_emails(about)
            phones = self._extract_phones(about)
            
            result = {
                'name': name,
                'title': title,
                'company': company,
                'location': location,
                'about': about,
                'experience': experience,
                'emails': emails,
                'phones': phones,
                'profile_url': url,
                'type': 'profile_detail'
            }
            
            results.append(result)
            
        except Exception as e:
            logger.error(f"Error parsing profile page: {str(e)}")
        
        return results
    
    def crawl(self) -> List[Dict[str, Any]]:
        """Override crawl method to add LinkedIn-specific handling"""
        logger.warning("LinkedIn spider is disabled by default due to terms of service")
        logger.warning("To use this spider, you must comply with LinkedIn's terms of service")
        
        # Return empty results for demo
        return [] 