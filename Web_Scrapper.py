import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ---------------------------
# Setup Selenium with auto-driver
# ---------------------------
options = Options()
options.add_argument("--headless")  # run in background (remove if you want to see the browser)
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ---------------------------
# Load NFL Team Stats Page
# ---------------------------
url = "https://www.nfl.com/stats/team-stats/"
driver.get(url)

WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "table.d3-o-table"))
)
time.sleep(2)

# ---------------------------
# Scrape Tables
# ---------------------------
tables = driver.find_elements(By.CSS_SELECTOR, "table.d3-o-table")

all_data = []
for table in tables:
    headers = [th.text for th in table.find_elements(By.CSS_SELECTOR, "thead th")]
    rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")

    for row in rows:
        cells = [td.text for td in row.find_elements(By.CSS_SELECTOR, "td")]
        if cells:
            all_data.append(dict(zip(headers, cells)))

df = pd.DataFrame(all_data)
print(df.head())

df.to_csv("nfl_team_stats.csv", index=False)

driver.quit()
print("\n✅ NFL Team Stats scraped and saved to nfl_team_stats.csv")
