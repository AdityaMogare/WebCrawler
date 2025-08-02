"""
Browser Manager - Handles headless browser operations for JS-rendered pages
"""
import time
from typing import Optional, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from utils.logger import setup_logger

logger = setup_logger(__name__)

class BrowserManager:
    """Manages headless browser instances for JS-rendered pages"""
    
    def __init__(self, browser_type: str = "chrome"):
        self.browser_type = browser_type.lower()
        self.driver = None
        self.wait_timeout = 10
        
    def _setup_chrome_driver(self) -> webdriver.Chrome:
        """Setup Chrome driver with headless options"""
        options = ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        # Disable images and CSS for faster loading
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2
        }
        options.add_experimental_option("prefs", prefs)
        
        return webdriver.Chrome(options=options)
    
    def _setup_firefox_driver(self) -> webdriver.Firefox:
        """Setup Firefox driver with headless options"""
        options = FirefoxOptions()
        options.add_argument("--headless")
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        
        return webdriver.Firefox(options=options)
    
    def get_driver(self) -> webdriver.Remote:
        """Get or create a browser driver"""
        if self.driver is None:
            try:
                if self.browser_type == "chrome":
                    self.driver = self._setup_chrome_driver()
                elif self.browser_type == "firefox":
                    self.driver = self._setup_firefox_driver()
                else:
                    raise ValueError(f"Unsupported browser type: {self.browser_type}")
                
                logger.info(f"Created {self.browser_type} driver")
                
            except Exception as e:
                logger.error(f"Failed to create {self.browser_type} driver: {str(e)}")
                raise
        
        return self.driver
    
    def get_page_content(self, url: str, wait_for_element: str = None) -> Optional[str]:
        """Get page content from a URL using headless browser"""
        driver = self.get_driver()
        
        try:
            logger.debug(f"Loading page: {url}")
            driver.get(url)
            
            # Wait for page to load
            if wait_for_element:
                try:
                    WebDriverWait(driver, self.wait_timeout).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, wait_for_element))
                    )
                except TimeoutException:
                    logger.warning(f"Timeout waiting for element: {wait_for_element}")
            
            # Additional wait for dynamic content
            time.sleep(2)
            
            # Get page source
            page_source = driver.page_source
            
            logger.debug(f"Successfully loaded page: {url}")
            return page_source
            
        except WebDriverException as e:
            logger.error(f"WebDriver error loading {url}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error loading {url}: {str(e)}")
            return None
    
    def click_element(self, selector: str, selector_type: str = "css") -> bool:
        """Click an element on the current page"""
        driver = self.get_driver()
        
        try:
            if selector_type == "css":
                element = WebDriverWait(driver, self.wait_timeout).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
            elif selector_type == "xpath":
                element = WebDriverWait(driver, self.wait_timeout).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
            else:
                raise ValueError(f"Unsupported selector type: {selector_type}")
            
            element.click()
            time.sleep(1)  # Wait for action to complete
            return True
            
        except TimeoutException:
            logger.warning(f"Timeout waiting for clickable element: {selector}")
            return False
        except Exception as e:
            logger.error(f"Error clicking element {selector}: {str(e)}")
            return False
    
    def fill_form(self, form_data: Dict[str, str]) -> bool:
        """Fill form fields on the current page"""
        driver = self.get_driver()
        
        try:
            for field_name, value in form_data.items():
                try:
                    # Try different selectors
                    selectors = [
                        f'input[name="{field_name}"]',
                        f'input[id="{field_name}"]',
                        f'input[placeholder*="{field_name}"]',
                        f'textarea[name="{field_name}"]',
                    ]
                    
                    element = None
                    for selector in selectors:
                        try:
                            element = WebDriverWait(driver, 2).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                            )
                            break
                        except TimeoutException:
                            continue
                    
                    if element:
                        element.clear()
                        element.send_keys(value)
                        logger.debug(f"Filled field {field_name}")
                    else:
                        logger.warning(f"Could not find field: {field_name}")
                        
                except Exception as e:
                    logger.warning(f"Error filling field {field_name}: {str(e)}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error filling form: {str(e)}")
            return False
    
    def scroll_page(self, scroll_pause_time: float = 1.0, max_scrolls: int = 5):
        """Scroll the page to load dynamic content"""
        driver = self.get_driver()
        
        try:
            last_height = driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            
            while scroll_count < max_scrolls:
                # Scroll down
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(scroll_pause_time)
                
                # Calculate new scroll height
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                
                last_height = new_height
                scroll_count += 1
                
            logger.debug(f"Scrolled page {scroll_count} times")
            
        except Exception as e:
            logger.error(f"Error scrolling page: {str(e)}")
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """Take a screenshot of the current page"""
        driver = self.get_driver()
        
        try:
            if not filename:
                filename = f"screenshot_{int(time.time())}.png"
            
            driver.save_screenshot(filename)
            logger.debug(f"Screenshot saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {str(e)}")
            return None
    
    def get_cookies(self) -> Dict[str, str]:
        """Get cookies from the current session"""
        driver = self.get_driver()
        
        try:
            cookies = driver.get_cookies()
            return {cookie['name']: cookie['value'] for cookie in cookies}
        except Exception as e:
            logger.error(f"Error getting cookies: {str(e)}")
            return {}
    
    def set_cookies(self, cookies: Dict[str, str]):
        """Set cookies for the current session"""
        driver = self.get_driver()
        
        try:
            for name, value in cookies.items():
                driver.add_cookie({'name': name, 'value': value})
            logger.debug(f"Set {len(cookies)} cookies")
        except Exception as e:
            logger.error(f"Error setting cookies: {str(e)}")
    
    def cleanup(self):
        """Clean up browser resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser driver closed")
            except Exception as e:
                logger.error(f"Error closing browser driver: {str(e)}")
            finally:
                self.driver = None 