import json
import time
from dataclasses import dataclass, asdict
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import logging
from dataclasses_json import dataclass_json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass_json
@dataclass
class SearchResult:
    """Data class to store search result information."""
    title: str
    url: str

class WebScraper:
    """A web scraper that searches Google and extracts search results."""
    
    def __init__(self, headless: bool = True):
        """Initialize the web scraper with Chrome WebDriver."""
        self.headless = headless
        self.driver = self._init_driver()
    
    def _init_driver(self):
        """Initialize and return a Chrome WebDriver instance."""
        options = webdriver.ChromeOptions()
        if self.headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)
    
    def search_google(self, query: str, max_retries: int = 3) -> List[SearchResult]:
        """
        Search Google for the given query and return search results.
        
        Args:
            query: The search term to look up
            max_retries: Maximum number of retry attempts
            
        Returns:
            List of SearchResult objects containing titles and URLs
        """
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Attempt {attempt + 1} of {max_retries} - Loading URL: {url}")
                self.driver.get(url)
                
                # Wait for search results to load
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.g"))
                )
                
                # Get page source and parse with BeautifulSoup
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                return self._parse_search_results(soup)
                
            except (TimeoutException, WebDriverException) as e:
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_retries - 1:
                    logger.error(f"All {max_retries} attempts failed")
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
    
    def _parse_search_results(self, soup) -> List[SearchResult]:
        """Parse search results from BeautifulSoup object."""
        results = []
        search_results = soup.select('div.g')
        
        for result in search_results:
            try:
                # Extract title and URL from the search result
                title_elem = result.select_one('h3')
                link_elem = result.find('a', href=True)
                
                if title_elem and link_elem:
                    title = title_elem.text.strip()
                    url = link_elem['href']
                    
                    # Skip Google's own links and empty URLs
                    if url.startswith('http') and 'google.com' not in url:
                        results.append(SearchResult(title=title, url=url))
                        
            except Exception as e:
                logger.warning(f"Error parsing search result: {str(e)}")
                continue
                
        return results
    
    def save_results(self, results: List[SearchResult], filename: str) -> None:
        """Save search results to a JSON file."""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump([asdict(result) for result in results], f, indent=2, ensure_ascii=False)
            logger.info(f"Successfully saved {len(results)} results to {filename}")
        except IOError as e:
            logger.error(f"Error saving results to {filename}: {str(e)}")
            raise
    
    def close(self):
        """Close the WebDriver."""
        if self.driver:
            self.driver.quit()

def main():
    """Main function to run the web scraper."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Web Scraper for Google Search Results')
    parser.add_argument('query', type=str, help='Search term to look up')
    parser.add_argument('--output', type=str, default='search_results.json', 
                       help='Output JSON file path (default: search_results.json)')
    parser.add_argument('--headless', action='store_true', 
                       help='Run browser in headless mode (default: True)')
    
    args = parser.parse_args()
    
    scraper = None
    try:
        scraper = WebScraper(headless=args.headless)
        results = scraper.search_google(args.query)
        
        if results:
            scraper.save_results(results, args.output)
            print(f"Successfully saved {len(results)} results to {args.output}")
        else:
            print("No results found or an error occurred.")
            
    except Exception as e:
        logger.error(f"An error occurred: {str(e)}")
        return 1
    finally:
        if scraper:
            scraper.close()
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
