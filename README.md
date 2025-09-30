# Web Scraper for Google Search Results

A robust Python script that searches Google for a given term, extracts search results (titles and URLs) from the first page, and saves them to a JSON file. The script includes error handling, retry logic, and unit tests.

## Features

- Searches Google and extracts search results
- Handles pagination and retries on failure
- Saves results to a JSON file
- Includes comprehensive unit tests
- Configurable headless mode
- Error handling and logging

## Prerequisites

- Python 3.7+
- Chrome browser installed
- ChromeDriver (automatically installed by webdriver-manager)

## Installation

1. Clone the repository
2. Install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python web_scraper.py "your search query"
```

### Advanced Usage

```bash
# Specify output file
python web_scraper.py "your search query" --output results.json

# Run in non-headless mode (shows browser)
python web_scraper.py "your search query" --headless False
```

### Running Tests

```bash
pytest test_web_scraper.py -v
```

## Output

The script saves search results in JSON format with the following structure:

```json
[
  {
    "title": "Search Result Title",
    "url": "https://example.com"
  },
  ...
]
```

## Error Handling

The script includes:
- Automatic retries on network failures
- Timeout handling
- Logging of errors and warnings
- Graceful cleanup of resources

## License

This project is open source and available under the [MIT License](LICENSE).
