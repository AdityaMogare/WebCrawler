"""
Variety Spider - Scrapes film industry data from Variety
"""
from typing import Dict, List, Any
from bs4 import BeautifulSoup
import re

from crawler.base_spider import BaseSpider
from utils.logger import setup_logger

logger = setup_logger(__name__)

class VarietySpider(BaseSpider):
    """Spider for scraping Variety film industry data"""
    
    def get_start_urls(self) -> List[str]:
        """Get starting URLs for Variety crawling"""
        return [
            "https://variety.com/t/film/",
            "https://variety.com/t/tv/",
            "https://variety.com/t/executives/",
            "https://variety.com/t/executives/executive-moves/",
        ]
    
    def parse_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Parse Variety page and extract film industry data"""
        results = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Check if this is a category page
            if "/t/" in url and not "/202" in url:
                results.extend(self._parse_category_page(soup, url))
            # Check if this is an article page
            elif "/202" in url or "/article/" in url:
                results.extend(self._parse_article_page(soup, url))
            # Check if this is an executive page
            elif "/executives/" in url:
                results.extend(self._parse_executive_page(soup, url))
            
        except Exception as e:
            logger.error(f"Error parsing Variety page {url}: {str(e)}")
        
        return results
    
    def _parse_category_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse Variety category page"""
        results = []
        
        try:
            # Find article links
            article_links = soup.find_all('a', href=re.compile(r'/202[0-9]/'))
            
            for link in article_links[:10]:  # Limit for demo
                try:
                    title = self._clean_text(link.get_text())
                    article_url = self._normalize_url(link.get('href', ''))
                    
                    if title and article_url:
                        result = {
                            'title': title,
                            'article_url': article_url,
                            'source_url': url,
                            'type': 'article_link'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing article link: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing category page: {str(e)}")
        
        return results
    
    def _parse_article_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse individual Variety article page"""
        results = []
        
        try:
            # Extract title
            title_elem = soup.find('h1') or soup.find('title')
            title = ""
            if title_elem:
                title = self._clean_text(title_elem.get_text())
            
            # Extract author
            author_elem = soup.find('a', class_='author') or soup.find('span', class_='author')
            author = ""
            if author_elem:
                author = self._clean_text(author_elem.get_text())
            
            # Extract date
            date_elem = soup.find('time') or soup.find('span', class_='date')
            date = ""
            if date_elem:
                date = self._clean_text(date_elem.get_text())
            
            # Extract content
            content_elem = soup.find('div', class_='entry-content') or soup.find('article')
            content = ""
            if content_elem:
                content = self._clean_text(content_elem.get_text())
            
            # Extract emails and phones from content
            emails = self._extract_emails(content)
            phones = self._extract_phones(content)
            
            # Extract company names (common in Variety articles)
            companies = self._extract_companies(content)
            
            # Extract people names
            people = self._extract_people_names(content)
            
            result = {
                'title': title,
                'author': author,
                'date': date,
                'content': content[:500] + "..." if len(content) > 500 else content,  # Truncate for demo
                'emails': emails,
                'phones': phones,
                'companies': companies,
                'people': people,
                'article_url': url,
                'type': 'article'
            }
            
            results.append(result)
            
        except Exception as e:
            logger.error(f"Error parsing article page: {str(e)}")
        
        return results
    
    def _parse_executive_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse Variety executive page"""
        results = []
        
        try:
            # Find executive listings
            exec_items = soup.find_all('div', class_='executive-item') or soup.find_all('article')
            
            for item in exec_items:
                try:
                    # Extract name
                    name_elem = item.find('h2') or item.find('h3') or item.find('a')
                    name = ""
                    if name_elem:
                        name = self._clean_text(name_elem.get_text())
                    
                    # Extract title/position
                    title_elem = item.find('span', class_='title') or item.find('div', class_='position')
                    title = ""
                    if title_elem:
                        title = self._clean_text(title_elem.get_text())
                    
                    # Extract company
                    company_elem = item.find('span', class_='company') or item.find('div', class_='company')
                    company = ""
                    if company_elem:
                        company = self._clean_text(company_elem.get_text())
                    
                    # Extract description
                    desc_elem = item.find('p') or item.find('div', class_='description')
                    description = ""
                    if desc_elem:
                        description = self._clean_text(desc_elem.get_text())
                    
                    # Extract contact info
                    emails = self._extract_emails(description)
                    phones = self._extract_phones(description)
                    
                    if name:  # Only add if we have a name
                        result = {
                            'name': name,
                            'title': title,
                            'company': company,
                            'description': description,
                            'emails': emails,
                            'phones': phones,
                            'source_url': url,
                            'type': 'executive'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing executive item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing executive page: {str(e)}")
        
        return results
    
    def _extract_companies(self, text: str) -> List[str]:
        """Extract company names from text"""
        companies = []
        
        # Common company patterns in Variety
        company_patterns = [
            r'\b[A-Z][a-zA-Z\s&]+(?:Studios?|Pictures?|Entertainment|Media|Group|Corp|Inc|LLC|Ltd)\b',
            r'\b[A-Z][a-zA-Z\s&]+(?:Film|Production|Distribution|Company)\b',
        ]
        
        for pattern in company_patterns:
            found_companies = re.findall(pattern, text)
            companies.extend(found_companies)
        
        return list(set(companies))  # Remove duplicates
    
    def _extract_people_names(self, text: str) -> List[str]:
        """Extract people names from text"""
        people = []
        
        # Common name patterns in Variety articles
        name_patterns = [
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # First Last
            r'\b[A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+\b',  # First M. Last
        ]
        
        for pattern in name_patterns:
            found_names = re.findall(pattern, text)
            people.extend(found_names)
        
        return list(set(people))  # Remove duplicates 