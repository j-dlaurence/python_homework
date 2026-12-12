# Assignment 8, Task 6: Scraping Structured Data
# Extracts the OWASP Top 10 security risks (title + link) and saves them to CSV.
#
# Note: the OWASP project page (https://owasp.org/www-project-top-ten/) was redesigned and
# no longer lists the ten risks itself. It now redirects to https://owasp.org/projects/top-ten
# and links to the current release (OWASP Top 10:2025), where the list lives. So this script
# starts at the page named in the assignment, follows the "OWASP Top 10 2025" link, and then
# uses XPath to pull the list that follows the "Top 10:2025 List" heading.

# J-D Laurence

from pathlib import Path
from time import sleep

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

PROJECT_URL = "https://owasp.org/www-project-top-ten/"
FALLBACK_LIST_URL = "https://owasp.org/Top10/2025/"
OUTPUT_DIR = Path(__file__).resolve().parent

# XPath: the link whose text names the current release
RELEASE_LINK_XPATH = "//a[contains(normalize-space(.), 'OWASP Top 10 2025')]"
# XPath: go to the heading, then across to the first <ol> sibling after it, then down to its links
LIST_LINKS_XPATH = "//h3[contains(., 'Top 10:2025 List')]/following-sibling::ol[1]//a"


def make_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)


def find_list_url(driver):
    """Open the project page and return the URL of the current Top 10 release."""
    driver.get(PROJECT_URL)
    try:
        # The new project page renders with JavaScript, so wait for the link to appear
        link = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, RELEASE_LINK_XPATH))
        )
        return link.get_attribute("href")
    except TimeoutException:
        print("Release link not found on the project page; using the known list URL.")
        return FALLBACK_LIST_URL


def main():
    driver = make_driver()
    vulnerabilities = []
    try:
        list_url = find_list_url(driver)
        sleep(2)  # polite pause before the second request
        driver.get(list_url)
        print("Reading:", driver.current_url)

        # Task 6: find each of the top 10 vulnerabilities with XPath
        links = driver.find_elements(By.XPATH, LIST_LINKS_XPATH)
        if not links:
            raise NoSuchElementException("Top 10 list not found - the page layout may have changed.")

        # Task 6: keep the title and href of each in a dict, accumulated in a list
        for link in links:
            title = link.text.strip()
            href = link.get_attribute("href")  # Selenium returns the absolute URL
            if title and href:
                vulnerabilities.append({"title": title, "href": href})
    except Exception as e:
        print(f"Exception: {type(e).__name__} {e}")
    finally:
        driver.quit()

    # Task 6: print the list to check the data
    for v in vulnerabilities:
        print(v)
    print(f"{len(vulnerabilities)} vulnerabilities found")

    # Task 6: write the list to owasp_top_10.csv
    pd.DataFrame(vulnerabilities).to_csv(OUTPUT_DIR / "owasp_top_10.csv", index=False)


if __name__ == "__main__":
    main()
