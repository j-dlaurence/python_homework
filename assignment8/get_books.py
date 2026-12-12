# Assignment 8: Introduction to Web Scraping
# Scrapes book listings from https://books.toscrape.com/ with Selenium,
# then saves them as CSV and JSON.

# J-D Laurence

import json
from pathlib import Path
from time import sleep

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://books.toscrape.com/"
OUTPUT_DIR = Path(__file__).resolve().parent  # always the assignment8 folder, wherever you run from

# Optional "further thought" extension: set to True to page through all 50 pages (1,000 books).
ALL_PAGES = False
PAUSE_SECONDS = 2  # polite delay between page requests


def make_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)


def scrape_page(driver, results):
    """Append one dict per book on the current page to results."""
    # Task 3: find all article elements for the book listings (tag + class)
    articles = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
    print(f"Found {len(articles)} books on {driver.current_url}")

    # Task 3: main loop
    for article in articles:
        # Title: the visible text is truncated, so read the title attribute of the <a> inside <h3>
        title = article.find_element(By.CSS_SELECTOR, "h3 > a").get_attribute("title")

        # Price: text of <p class="price_color">
        price = article.find_element(By.CSS_SELECTOR, "p.price_color").text

        # Rating: stored in the class name, e.g. class="star-rating Three"
        rating_classes = article.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
        rating = rating_classes.replace("star-rating", "").strip()

        results.append({"Title": title, "Price": price, "Rating": rating})


def next_page_url(driver):
    """Return the URL of the next page, or None on the last page."""
    try:
        return driver.find_element(By.CSS_SELECTOR, "li.next > a").get_attribute("href")
    except NoSuchElementException:
        return None


def main():
    driver = make_driver()
    # Task 3: create an empty list for the results
    results = []
    try:
        # Task 3: load the Books to Scrape homepage
        driver.get(BASE_URL)
        scrape_page(driver, results)

        # Optional: follow the "next" button through every page, pausing between requests
        while ALL_PAGES:
            url = next_page_url(driver)
            if url is None:
                break
            sleep(PAUSE_SECONDS)
            driver.get(url)
            scrape_page(driver, results)
    except Exception as e:
        print(f"Exception: {type(e).__name__} {e}")
    finally:
        driver.quit()

    # Task 3: build a DataFrame from the list of dicts and print it
    df = pd.DataFrame(results)
    print(df)

    # Task 4: write the DataFrame to CSV
    df.to_csv(OUTPUT_DIR / "get_books.csv", index=False)

    # Task 4: write the results list to JSON
    with open(OUTPUT_DIR / "get_books.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(f"Saved {len(results)} books to get_books.csv and get_books.json")


if __name__ == "__main__":
    main()
