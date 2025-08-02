"""
IMDb Spider - Scrapes film industry data from IMDb
"""
from typing import Dict, List, Any
from bs4 import BeautifulSoup
import re

from crawler.base_spider import BaseSpider
from utils.logger import setup_logger

logger = setup_logger(__name__)

class IMDbSpider(BaseSpider):
    """Spider for scraping IMDb film industry data"""
    
    def get_start_urls(self) -> List[str]:
        """Get starting URLs for IMDb crawling"""
        return [
            "https://www.imdb.com/search/name/?birth_date=1960-01-01,1990-12-31&adult=include&count=50&start=1",
            "https://www.imdb.com/search/name/?birth_date=1990-01-01,2000-12-31&adult=include&count=50&start=1",
            "https://www.imdb.com/search/title/?title_type=feature&release_date=2020-01-01,2024-12-31&count=50&start=1",
        ]
    
    def parse_page(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Parse IMDb page and extract film industry data"""
        results = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Check if this is a name search page
            if "search/name" in url:
                results.extend(self._parse_name_search_page(soup, url))
            # Check if this is a title search page
            elif "search/title" in url:
                results.extend(self._parse_title_search_page(soup, url))
            # Check if this is a person page
            elif "/name/" in url and not "search" in url:
                results.extend(self._parse_person_page(soup, url))
            # Check if this is a movie page
            elif "/title/" in url and not "search" in url:
                results.extend(self._parse_movie_page(soup, url))
            
        except Exception as e:
            logger.error(f"Error parsing IMDb page {url}: {str(e)}")
        
        return results
    
    def _parse_name_search_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse IMDb name search results page"""
        results = []
        
        try:
            # Find all name result items
            name_items = soup.find_all('div', class_='lister-item mode-detail')
            
            for item in name_items:
                try:
                    # Extract name
                    name_elem = item.find('a')
                    if not name_elem:
                        continue
                    
                    name = self._clean_text(name_elem.get_text())
                    name_url = self._normalize_url(name_elem.get('href', ''))
                    
                    # Extract profession
                    profession_elem = item.find('p', class_='text-muted')
                    profession = ""
                    if profession_elem:
                        profession = self._clean_text(profession_elem.get_text())
                    
                    # Extract known for
                    known_for_elem = item.find('p', class_='text-muted text-small')
                    known_for = ""
                    if known_for_elem:
                        known_for = self._clean_text(known_for_elem.get_text())
                    
                    # Extract birth info
                    birth_elem = item.find('span', class_='birth-date')
                    birth_date = ""
                    if birth_elem:
                        birth_date = self._clean_text(birth_elem.get_text())
                    
                    # Extract emails and phones from description
                    description_elem = item.find('p', class_='text-muted')
                    description = ""
                    if description_elem:
                        description = description_elem.get_text()
                    
                    emails = self._extract_emails(description)
                    phones = self._extract_phones(description)
                    
                    result = {
                        'name': name,
                        'profession': profession,
                        'known_for': known_for,
                        'birth_date': birth_date,
                        'profile_url': name_url,
                        'emails': emails,
                        'phones': phones,
                        'source_url': url,
                        'type': 'person'
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.warning(f"Error parsing name item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing name search page: {str(e)}")
        
        return results
    
    def _parse_title_search_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse IMDb title search results page"""
        results = []
        
        try:
            # Find all title result items
            title_items = soup.find_all('div', class_='lister-item mode-advanced')
            
            for item in title_items:
                try:
                    # Extract title
                    title_elem = item.find('a')
                    if not title_elem:
                        continue
                    
                    title = self._clean_text(title_elem.get_text())
                    title_url = self._normalize_url(title_elem.get('href', ''))
                    
                    # Extract year
                    year_elem = item.find('span', class_='lister-item-year')
                    year = ""
                    if year_elem:
                        year = self._clean_text(year_elem.get_text())
                    
                    # Extract genre
                    genre_elem = item.find('span', class_='genre')
                    genre = ""
                    if genre_elem:
                        genre = self._clean_text(genre_elem.get_text())
                    
                    # Extract director
                    director_elem = item.find('a', href=re.compile(r'/name/'))
                    director = ""
                    director_url = ""
                    if director_elem:
                        director = self._clean_text(director_elem.get_text())
                        director_url = self._normalize_url(director_elem.get('href', ''))
                    
                    result = {
                        'title': title,
                        'year': year,
                        'genre': genre,
                        'director': director,
                        'director_url': director_url,
                        'title_url': title_url,
                        'source_url': url,
                        'type': 'movie'
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.warning(f"Error parsing title item: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error parsing title search page: {str(e)}")
        
        return results
    
    def _parse_person_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse individual IMDb person page"""
        results = []
        
        try:
            # Extract name
            name_elem = soup.find('h1', class_='header')
            name = ""
            if name_elem:
                name = self._clean_text(name_elem.get_text())
            
            # Extract profession
            profession_elem = soup.find('div', id='name-job-categories')
            profession = ""
            if profession_elem:
                profession = self._clean_text(profession_elem.get_text())
            
            # Extract birth info
            birth_elem = soup.find('div', id='name-born-info')
            birth_info = ""
            if birth_elem:
                birth_info = self._clean_text(birth_elem.get_text())
            
            # Extract biography
            bio_elem = soup.find('div', class_='soda')
            biography = ""
            if bio_elem:
                biography = self._clean_text(bio_elem.get_text())
            
            # Extract emails and phones from biography
            emails = self._extract_emails(biography)
            phones = self._extract_phones(biography)
            
            # Extract known for
            known_for_items = soup.find_all('div', class_='knownfor-title')
            known_for = []
            for item in known_for_items:
                title_elem = item.find('a')
                if title_elem:
                    known_for.append(self._clean_text(title_elem.get_text()))
            
            result = {
                'name': name,
                'profession': profession,
                'birth_info': birth_info,
                'biography': biography,
                'known_for': known_for,
                'emails': emails,
                'phones': phones,
                'profile_url': url,
                'type': 'person_detail'
            }
            
            results.append(result)
            
        except Exception as e:
            logger.error(f"Error parsing person page: {str(e)}")
        
        return results
    
    def _parse_movie_page(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse individual IMDb movie page"""
        results = []
        
        try:
            # Extract title
            title_elem = soup.find('h1', {'data-testid': 'hero-title-block__title'})
            title = ""
            if title_elem:
                title = self._clean_text(title_elem.get_text())
            
            # Extract year
            year_elem = soup.find('span', {'data-testid': 'hero-title-block__metadata'})
            year = ""
            if year_elem:
                year = self._clean_text(year_elem.get_text())
            
            # Extract director
            director_elem = soup.find('a', href=re.compile(r'/name/.*director'))
            director = ""
            director_url = ""
            if director_elem:
                director = self._clean_text(director_elem.get_text())
                director_url = self._normalize_url(director_elem.get('href', ''))
            
            # Extract cast
            cast_items = soup.find_all('a', href=re.compile(r'/name/'), limit=10)
            cast = []
            for item in cast_items:
                cast.append(self._clean_text(item.get_text()))
            
            # Extract plot
            plot_elem = soup.find('span', {'data-testid': 'plot-summary'})
            plot = ""
            if plot_elem:
                plot = self._clean_text(plot_elem.get_text())
            
            result = {
                'title': title,
                'year': year,
                'director': director,
                'director_url': director_url,
                'cast': cast,
                'plot': plot,
                'movie_url': url,
                'type': 'movie_detail'
            }
            
            results.append(result)
            
        except Exception as e:
            logger.error(f"Error parsing movie page: {str(e)}")
        
        return results 