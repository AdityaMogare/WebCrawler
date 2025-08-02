"""
Film Festival Spider - Scrapes film festival data and director information
"""
from typing import Dict, List, Any
from bs4 import BeautifulSoup
import re

from crawler.base_spider import BaseSpider
from utils.logger import setup_logger

logger = setup_logger(__name__)

class FilmFestivalSpider(BaseSpider):
    """Spider for scraping film festival data"""
    
    def get_start_urls(self) -> List[str]:
        """Get starting URLs for film festival crawling"""
        return [
            "https://www.filmfestivals.com/directors",
            "https://www.filmfestivals.com/festivals",
            "https://www.filmfestivals.com/news",
            "https://www.sundance.org/artists/",
            "https://www.cannes.com/en/artists/",
        ]
    
    def parse_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Parse film festival page and extract data"""
        results = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Check if this is a directors page
            if "directors" in url:
                results.extend(self._parse_directors_page(soup, url))
            # Check if this is a festivals page
            elif "festivals" in url:
                results.extend(self._parse_festivals_page(soup, url))
            # Check if this is a news page
            elif "news" in url:
                results.extend(self._parse_news_page(soup, url))
            # Check if this is an artists page
            elif "artists" in url:
                results.extend(self._parse_artists_page(soup, url))
            
        except Exception as e:
            logger.error(f"Error parsing film festival page {url}: {str(e)}")
        
        return results
    
    def _parse_directors_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse film festival directors page"""
        results = []
        
        try:
            # Find director listings
            director_items = soup.find_all('div', class_='director-item') or soup.find_all('article')
            
            for item in director_items:
                try:
                    # Extract name
                    name_elem = item.find('h2') or item.find('h3') or item.find('a')
                    name = ""
                    if name_elem:
                        name = self._clean_text(name_elem.get_text())
                    
                    # Extract bio/description
                    bio_elem = item.find('p') or item.find('div', class_='bio')
                    bio = ""
                    if bio_elem:
                        bio = self._clean_text(bio_elem.get_text())
                    
                    # Extract films
                    films_elem = item.find('div', class_='films') or item.find('ul')
                    films = []
                    if films_elem:
                        film_items = films_elem.find_all('li')
                        for film_item in film_items:
                            films.append(self._clean_text(film_item.get_text()))
                    
                    # Extract contact info
                    emails = self._extract_emails(bio)
                    phones = self._extract_phones(bio)
                    
                    if name:  # Only add if we have a name
                        result = {
                            'name': name,
                            'bio': bio,
                            'films': films,
                            'emails': emails,
                            'phones': phones,
                            'source_url': url,
                            'type': 'director'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing director item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing directors page: {str(e)}")
        
        return results
    
    def _parse_festivals_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse film festivals page"""
        results = []
        
        try:
            # Find festival listings
            festival_items = soup.find_all('div', class_='festival-item') or soup.find_all('article')
            
            for item in festival_items:
                try:
                    # Extract festival name
                    name_elem = item.find('h2') or item.find('h3') or item.find('a')
                    name = ""
                    if name_elem:
                        name = self._clean_text(name_elem.get_text())
                    
                    # Extract location
                    location_elem = item.find('span', class_='location') or item.find('div', class_='location')
                    location = ""
                    if location_elem:
                        location = self._clean_text(location_elem.get_text())
                    
                    # Extract dates
                    dates_elem = item.find('span', class_='dates') or item.find('div', class_='dates')
                    dates = ""
                    if dates_elem:
                        dates = self._clean_text(dates_elem.get_text())
                    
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
                            'festival_name': name,
                            'location': location,
                            'dates': dates,
                            'description': description,
                            'emails': emails,
                            'phones': phones,
                            'source_url': url,
                            'type': 'festival'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing festival item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing festivals page: {str(e)}")
        
        return results
    
    def _parse_news_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse film festival news page"""
        results = []
        
        try:
            # Find news articles
            news_items = soup.find_all('div', class_='news-item') or soup.find_all('article')
            
            for item in news_items:
                try:
                    # Extract title
                    title_elem = item.find('h2') or item.find('h3') or item.find('a')
                    title = ""
                    if title_elem:
                        title = self._clean_text(title_elem.get_text())
                    
                    # Extract date
                    date_elem = item.find('time') or item.find('span', class_='date')
                    date = ""
                    if date_elem:
                        date = self._clean_text(date_elem.get_text())
                    
                    # Extract content
                    content_elem = item.find('p') or item.find('div', class_='content')
                    content = ""
                    if content_elem:
                        content = self._clean_text(content_elem.get_text())
                    
                    # Extract people mentioned
                    people = self._extract_people_names(content)
                    
                    # Extract contact info
                    emails = self._extract_emails(content)
                    phones = self._extract_phones(content)
                    
                    if title:  # Only add if we have a title
                        result = {
                            'title': title,
                            'date': date,
                            'content': content[:300] + "..." if len(content) > 300 else content,
                            'people': people,
                            'emails': emails,
                            'phones': phones,
                            'source_url': url,
                            'type': 'news'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing news item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing news page: {str(e)}")
        
        return results
    
    def _parse_artists_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse artists page (Sundance, Cannes, etc.)"""
        results = []
        
        try:
            # Find artist listings
            artist_items = soup.find_all('div', class_='artist-item') or soup.find_all('article')
            
            for item in artist_items:
                try:
                    # Extract name
                    name_elem = item.find('h2') or item.find('h3') or item.find('a')
                    name = ""
                    if name_elem:
                        name = self._clean_text(name_elem.get_text())
                    
                    # Extract role/title
                    role_elem = item.find('span', class_='role') or item.find('div', class_='role')
                    role = ""
                    if role_elem:
                        role = self._clean_text(role_elem.get_text())
                    
                    # Extract bio
                    bio_elem = item.find('p') or item.find('div', class_='bio')
                    bio = ""
                    if bio_elem:
                        bio = self._clean_text(bio_elem.get_text())
                    
                    # Extract films/projects
                    projects_elem = item.find('div', class_='projects') or item.find('ul')
                    projects = []
                    if projects_elem:
                        project_items = projects_elem.find_all('li')
                        for project_item in project_items:
                            projects.append(self._clean_text(project_item.get_text()))
                    
                    # Extract contact info
                    emails = self._extract_emails(bio)
                    phones = self._extract_phones(bio)
                    
                    if name:  # Only add if we have a name
                        result = {
                            'name': name,
                            'role': role,
                            'bio': bio,
                            'projects': projects,
                            'emails': emails,
                            'phones': phones,
                            'source_url': url,
                            'type': 'artist'
                        }
                        results.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error parsing artist item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing artists page: {str(e)}")
        
        return results
    
    def _extract_people_names(self, text: str) -> List[str]:
        """Extract people names from text"""
        people = []
        
        # Common name patterns in film festival content
        name_patterns = [
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # First Last
            r'\b[A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+\b',  # First M. Last
            r'\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b',  # First Middle Last
        ]
        
        for pattern in name_patterns:
            found_names = re.findall(pattern, text)
            people.extend(found_names)
        
        return list(set(people))  # Remove duplicates 