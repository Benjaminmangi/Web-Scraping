import pytest
from web_scraper import WebScraper, SearchResult
from bs4 import BeautifulSoup

# Test data
TEST_HTML = """
<div class="g">
    <div>
        <h3>Test Title 1</h3>
        <div>
            <a href="https://example1.com">Example 1</a>
        </div>
    </div>
</div>
<div class="g">
    <div>
        <h3>Test Title 2</h3>
        <div>
            <a href="https://example2.com">Example 2</a>
        </div>
    </div>
</div>
"""

class TestWebScraper:
    def test_parse_search_results(self):
        """Test parsing of search results from HTML."""
        # Arrange
        scraper = WebScraper()
        soup = BeautifulSoup(TEST_HTML, 'html.parser')
        
        # Act
        results = scraper._parse_search_results(soup)
        
        # Assert
        assert len(results) == 2
        assert results[0].title == "Test Title 1"
        assert results[0].url == "https://example1.com"
        assert results[1].title == "Test Title 2"
        assert results[1].url == "https://example2.com"
    
    def test_parse_empty_results(self):
        """Test parsing when no results are found."""
        # Arrange
        scraper = WebScraper()
        soup = BeautifulSoup("<div></div>", 'html.parser')
        
        # Act
        results = scraper._parse_search_results(soup)
        
        # Assert
        assert len(results) == 0

class TestSearchResult:
    def test_search_result_serialization(self):
        """Test serialization of SearchResult to/from JSON."""
        # Arrange
        result = SearchResult(
            title="Test Title",
            url="https://example.com"
        )
        
        # Act
        json_str = result.to_json()
        deserialized = SearchResult.from_json(json_str)
        
        # Assert
        assert deserialized.title == result.title
        assert deserialized.url == result.url

@pytest.fixture
def mock_webdriver(mocker):
    """Fixture to mock WebDriver for testing search functionality."""
    mock_driver = mocker.MagicMock()
    mock_driver.page_source = TEST_HTML
    
    mocker.patch('webdriver_manager.chrome.ChromeDriverManager.install')
    mocker.patch('selenium.webdriver.Chrome', return_value=mock_driver)
    
    return mock_driver

def test_search_google(mock_webdriver):
    """Test the search_google method with mocked WebDriver."""
    # Arrange
    scraper = WebScraper()
    
    # Act
    results = scraper.search_google("test query")
    
    # Assert
    assert len(results) == 2
    assert results[0].title == "Test Title 1"
    assert results[0].url == "https://example1.com"
    mock_webdriver.get.assert_called_once()

def test_save_results(tmp_path):
    """Test saving results to a file."
    # Arrange
    from web_scraper import WebScraper
    import json
    
    scraper = WebScraper()
    results = [
        SearchResult("Title 1", "https://example1.com"),
        SearchResult("Title 2", "https://example2.com")
    ]
    
    test_file = tmp_path / "test_results.json"
    
    # Act
    scraper.save_results(results, str(test_file))
    
    # Assert
    assert test_file.exists()
    
    with open(test_file, 'r', encoding='utf-8') as f:
        saved_data = json.load(f)
        
    assert len(saved_data) == 2
    assert saved_data[0]["title"] == "Title 1"
    assert saved_data[0]["url"] == "https://example1.com"
