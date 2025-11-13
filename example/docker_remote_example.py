"""
Example: Connecting to Dockerized undetected-chromedriver from Host

This script demonstrates how to connect to a Chrome instance running
in Docker from your host machine for web scraping.

Prerequisites:
1. Docker container is running: docker-compose up -d
2. Chrome is accessible at: http://localhost:4444/wd/hub
3. Install dependencies: pip install selenium undetected-chromedriver

Usage:
    python docker_remote_example.py
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def create_remote_driver(host='localhost', port=4444):
    """
    Create a Remote WebDriver connection to Dockerized Chrome

    Args:
        host: Docker host IP (localhost, 10.0.0.19, etc.)
        port: WebDriver port (default 4444)

    Returns:
        WebDriver instance
    """
    chrome_options = Options()

    # Essential options for Docker Chrome
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')

    # Optional: Run headless (faster, no GUI)
    # chrome_options.add_argument('--headless=new')

    # Optional: Set window size
    chrome_options.add_argument('--window-size=1920,1080')

    # Optional: Disable images for faster loading
    # prefs = {'profile.managed_default_content_settings.images': 2}
    # chrome_options.add_experimental_option('prefs', prefs)

    # Optional: Set user agent
    # chrome_options.add_argument('user-agent=Mozilla/5.0 ...')

    # Connect to remote Chrome
    command_executor = f'http://{host}:{port}/wd/hub'
    print(f"Connecting to Chrome at: {command_executor}")

    driver = webdriver.Remote(
        command_executor=command_executor,
        options=chrome_options
    )

    # Set timeouts
    driver.set_page_load_timeout(30)
    driver.implicitly_wait(10)

    return driver


def example_basic_scraping():
    """Basic example: Scrape a simple website"""
    driver = None
    try:
        # Create driver
        driver = create_remote_driver()

        # Navigate to website
        print("Navigating to example.com...")
        driver.get('https://example.com')

        # Get page title
        print(f"Page title: {driver.title}")

        # Find element
        heading = driver.find_element(By.TAG_NAME, 'h1')
        print(f"Heading text: {heading.text}")

        # Get page source
        html_length = len(driver.page_source)
        print(f"Page source length: {html_length} characters")

        # Take screenshot
        driver.save_screenshot('screenshot.png')
        print("Screenshot saved: screenshot.png")

    finally:
        if driver:
            driver.quit()
            print("Driver closed")


def example_advanced_scraping():
    """Advanced example: Scrape with waits and multiple pages"""
    driver = None
    try:
        driver = create_remote_driver()

        # Example 1: Google search
        print("\n=== Google Search Example ===")
        driver.get('https://www.google.com')

        # Wait for search box
        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, 'q'))
        )

        # Perform search
        search_box.send_keys('web scraping')
        search_box.submit()

        # Wait for results
        time.sleep(2)
        print(f"Results page title: {driver.title}")

        # Example 2: Navigate multiple pages
        print("\n=== Multiple Pages Example ===")
        pages = [
            'https://httpbin.org/html',
            'https://httpbin.org/json',
            'https://httpbin.org/user-agent'
        ]

        for url in pages:
            driver.get(url)
            print(f"Visited: {url}")
            print(f"Title: {driver.title}")
            time.sleep(1)

    finally:
        if driver:
            driver.quit()


def example_with_different_hosts():
    """Example: Connect to Chrome on different network hosts"""
    # Example connection URLs for different scenarios

    # Scenario 1: Same machine (localhost)
    # driver = create_remote_driver(host='localhost', port=4444)

    # Scenario 2: Different machine on local network
    # driver = create_remote_driver(host='10.0.0.19', port=4444)

    # Scenario 3: Multiple Chrome workers
    # driver1 = create_remote_driver(host='localhost', port=4444)
    # driver2 = create_remote_driver(host='localhost', port=4445)
    # driver3 = create_remote_driver(host='localhost', port=4446)

    print("See code comments for different connection examples")


def example_parallel_scraping():
    """Example: Use multiple Chrome instances for parallel scraping"""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    def scrape_url(url, port=4444):
        """Scrape a single URL"""
        driver = None
        try:
            driver = create_remote_driver(port=port)
            driver.get(url)
            title = driver.title
            return {'url': url, 'title': title, 'success': True}
        except Exception as e:
            return {'url': url, 'error': str(e), 'success': False}
        finally:
            if driver:
                driver.quit()

    # URLs to scrape
    urls = [
        'https://example.com',
        'https://httpbin.org/html',
        'https://www.wikipedia.org',
        'https://github.com',
    ]

    # Scrape in parallel using ThreadPoolExecutor
    print("\n=== Parallel Scraping Example ===")
    with ThreadPoolExecutor(max_workers=3) as executor:
        # Submit tasks
        futures = {executor.submit(scrape_url, url): url for url in urls}

        # Process results as they complete
        for future in as_completed(futures):
            result = future.result()
            if result['success']:
                print(f"✓ {result['url']}: {result['title']}")
            else:
                print(f"✗ {result['url']}: {result['error']}")


def example_error_handling():
    """Example: Proper error handling"""
    driver = None
    try:
        driver = create_remote_driver()

        # Try to scrape with error handling
        try:
            driver.get('https://example.com')
            print("✓ Successfully loaded example.com")
        except Exception as e:
            print(f"✗ Failed to load page: {e}")

        # Try to find element with error handling
        try:
            element = driver.find_element(By.ID, 'nonexistent')
        except Exception as e:
            print(f"✓ Element not found (expected): {type(e).__name__}")

        # Try invalid URL
        try:
            driver.get('not-a-valid-url')
        except Exception as e:
            print(f"✓ Invalid URL error (expected): {type(e).__name__}")

    except Exception as e:
        print(f"✗ Driver connection failed: {e}")
        print("Make sure Docker container is running: docker-compose up -d")
    finally:
        if driver:
            driver.quit()


def check_docker_connection(host='localhost', port=4444):
    """Check if Docker Chrome is accessible"""
    import requests

    try:
        url = f'http://{host}:{port}/status'
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✓ Chrome is ready at {host}:{port}")
            return True
        else:
            print(f"✗ Chrome returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to {host}:{port}")
        print("  Make sure Docker container is running:")
        print("  docker-compose up -d")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("Docker Remote Chrome Example")
    print("=" * 60)

    # Check connection first
    if not check_docker_connection():
        print("\n❌ Docker Chrome is not accessible")
        print("Start it with: docker-compose up -d")
        exit(1)

    print("\n" + "=" * 60)

    # Run examples
    try:
        # Basic example
        example_basic_scraping()

        # Uncomment to try other examples:
        # example_advanced_scraping()
        # example_parallel_scraping()
        # example_error_handling()

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("✓ Examples completed")
    print("=" * 60)
