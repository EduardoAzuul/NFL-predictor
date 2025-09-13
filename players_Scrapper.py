import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from concurrent.futures import ProcessPoolExecutor, as_completed

# ---------------------------
# Selenium Options Factory
# ---------------------------
def get_driver():
    options = Options()
    options.add_argument("--headless")  
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

# ---------------------------
# Scrape one category (function to run in parallel)
# ---------------------------
def scrape_category(args):
    name, url = args
    driver = get_driver()

    try:
        driver.get(url)
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "table.d3-o-table"))
        )
        time.sleep(2)

        all_data = []
        headers = []
        page_num = 1

        while True:
            table = driver.find_element(By.CSS_SELECTOR, "table.d3-o-table")

            if not headers:
                headers = [th.text for th in table.find_elements(By.CSS_SELECTOR, "thead th")]

            rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")
            for row in rows:
                cells = [td.text for td in row.find_elements(By.CSS_SELECTOR, "td")]
                if cells:
                    all_data.append(dict(zip(headers, cells)))

            est_total = 700
            percent = min(100, round((len(all_data)/est_total)*100, 1))
            print(f"[{name}] Page {page_num} → {len(all_data)} players ({percent}%)")

            try:
                next_button = driver.find_element(By.CSS_SELECTOR, "a.nfl-o-table-pagination__next")
                if "disabled" in next_button.get_attribute("class"):
                    break
                driver.execute_script("arguments[0].click();", next_button)
                page_num += 1
                time.sleep(2)
            except:
                break

        df = pd.DataFrame(all_data)
        safe_name = name.lower().replace(" ", "_")
        filename = f"players_{safe_name}_2024.csv"
        df.to_csv(filename, index=False)
        print(f"✅ {name} stats completed: {len(df)} players (saved {filename})\n")

    finally:
        driver.quit()

# ---------------------------
# Get categories dynamically
# ---------------------------
def get_categories():
    driver = get_driver()
    base_url = "https://www.nfl.com/stats/player-stats/category/passing/2024/reg/all/passingyards/desc"
    driver.get(base_url)

    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "ul.d3-o-tabs li a"))
    )

    tab_links = driver.find_elements(By.CSS_SELECTOR, "ul.d3-o-tabs li a")
    categories = {}
    for link in tab_links:
        name = link.text.strip()
        href = link.get_attribute("href")
        if href and name:
            if href.startswith("/"):
                href = "https://www.nfl.com" + href
            categories[name] = href

    driver.quit()
    return categories

# ---------------------------
# Run all categories in parallel
# ---------------------------
if __name__ == "__main__":
    categories = get_categories()
    print("📊 Categories found:", list(categories.keys()))

    with ProcessPoolExecutor(max_workers=4) as executor:  # adjust workers depending on your CPU/RAM
        futures = [executor.submit(scrape_category, (name, url)) for name, url in categories.items()]
        for future in as_completed(futures):
            future.result()

    print("\n🏈 All categories scraped in parallel successfully (2024)")
