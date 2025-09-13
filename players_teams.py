import time
import pandas as pd
import tkinter as tk
from tkinter import ttk
from concurrent.futures import ProcessPoolExecutor, as_completed

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ==============================
# Selenium setup
# ==============================
def get_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ==============================
# Diccionario de equipos NFL
# ==============================
teams = {
    "Arizona Cardinals": "arizona-cardinals",
    "Atlanta Falcons": "atlanta-falcons",
    "Baltimore Ravens": "baltimore-ravens",
    "Buffalo Bills": "buffalo-bills",
    "Carolina Panthers": "carolina-panthers",
    "Chicago Bears": "chicago-bears",
    "Cincinnati Bengals": "cincinnati-bengals",
    "Cleveland Browns": "cleveland-browns",
    "Dallas Cowboys": "dallas-cowboys",
    "Denver Broncos": "denver-broncos",
    "Detroit Lions": "detroit-lions",
    "Green Bay Packers": "green-bay-packers",
    "Houston Texans": "houston-texans",
    "Indianapolis Colts": "indianapolis-colts",
    "Jacksonville Jaguars": "jacksonville-jaguars",
    "Kansas City Chiefs": "kansas-city-chiefs",
    "Las Vegas Raiders": "las-vegas-raiders",
    "Los Angeles Chargers": "los-angeles-chargers",
    "Los Angeles Rams": "los-angeles-rams",
    "Miami Dolphins": "miami-dolphins",
    "Minnesota Vikings": "minnesota-vikings",
    "New England Patriots": "new-england-patriots",
    "New Orleans Saints": "new-orleans-saints",
    "New York Giants": "new-york-giants",
    "New York Jets": "new-york-jets",
    "Philadelphia Eagles": "philadelphia-eagles",
    "Pittsburgh Steelers": "pittsburgh-steelers",
    "San Francisco 49ers": "san-francisco-49ers",
    "Seattle Seahawks": "seattle-seahawks",
    "Tampa Bay Buccaneers": "tampa-bay-buccaneers",
    "Tennessee Titans": "tennessee-titans",
    "Washington Commanders": "washington-commanders"
}

# ==============================
# Scraper de roster de un equipo
# ==============================
def scrape_team(args):
    team_name, slug = args
    driver = get_driver()
    url = f"https://www.nfl.com/teams/{slug}/roster/"
    driver.get(url)

    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "table.d3-o-table"))
    )
    time.sleep(2)

    table = driver.find_element(By.CSS_SELECTOR, "table.d3-o-table")
    headers = [th.text for th in table.find_elements(By.CSS_SELECTOR, "thead th")]
    rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")

    data = []
    for row in rows:
        cells = [td.text for td in row.find_elements(By.CSS_SELECTOR, "td")]
        if cells:
            player_info = dict(zip(headers, cells))
            filtered = {
                "Team": team_name,
                "Player": player_info.get("Player", ""),
                "Number": player_info.get("No", ""),
                "Position": player_info.get("Pos", "")
            }
            data.append(filtered)

    driver.quit()
    return pd.DataFrame(data)

# ==============================
# Mostrar DataFrame en ventana
# ==============================
def show_dataframe(df):
    root = tk.Tk()
    root.title("NFL Rosters")

    frame = ttk.Frame(root)
    frame.pack(fill="both", expand=True)

    tree = ttk.Treeview(frame, columns=list(df.columns), show="headings")
    tree.pack(fill="both", expand=True)

    # Encabezados
    for col in df.columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)

    # Filas
    for _, row in df.iterrows():
        tree.insert("", "end", values=list(row))

    root.mainloop()

# ==============================
# MAIN
# ==============================
if __name__ == "__main__":
    all_rosters = []
    total_teams = len(teams)
    completed = 0

    with ProcessPoolExecutor(max_workers=6) as executor:  # ajusta workers según tu PC
        futures = [executor.submit(scrape_team, (team_name, slug)) for team_name, slug in teams.items()]
        for future in as_completed(futures):
            all_rosters.append(future.result())
            completed += 1
            percent = round((completed / total_teams) * 100, 1)
            print(f"✅ Progreso: {completed}/{total_teams} equipos ({percent}%)")

    df_all = pd.concat(all_rosters, ignore_index=True)
    df_all.to_csv("nfl_rosters_parallel.csv", index=False)
    print("\n🏈 Scraping completo. Archivo generado: nfl_rosters_parallel.csv")

    # Mostrar en ventana
    show_dataframe(df_all)
