import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk

# ==============================
# Puntos máximos por posición
# ==============================
points_map = {
    "QB": 20, "RB": 15, "WR": 13, "TE": 8,
    "T": 13, "G": 10, "C": 8,
    "DE": 10, "DT": 7,
    "MLB": 7, "OLB": 8,
    "CB": 12, "S": 10,
    "K": 5, "P": 5
}

# ==============================
# Estadísticas relevantes por posición
# ==============================
pos_stats = {
    "QB": ["Pass Yds", "TD", "INT"],
    "RB": ["Rush Yds", "TD"],
    "WR": ["Rec Yds", "TD"],
    "TE": ["Rec Yds", "TD"],
    "T": [], "G": [], "C": [],
    "DE": ["Tackles", "Sacks"],
    "DT": ["Tackles", "Sacks"],
    "MLB": ["Tackles", "Sacks"],
    "OLB": ["Tackles", "Sacks"],
    "CB": ["Interceptions", "Tackles"],
    "S": ["Interceptions", "Tackles"],
    "K": ["FGM", "FGA"],
    "P": ["Punt Yds", "AVG"]
}

# ==============================
# Evaluación de jugadores
# ==============================
def evaluate_players(roster_df, stats_df, points_map, pos_stats, min_ratio=0.3):
    """
    min_ratio: proporción mínima del puntaje (ej: 0.3 -> el peor jugador aún tiene 30% del puntaje máximo).
    """
    df = pd.merge(roster_df, stats_df, on="Player", how="left")
    df["Position"] = df["Position"].str.upper().str.strip()
    df["Score"] = 0.0

    for pos, group in df.groupby("Position"):
        max_points = points_map.get(pos, 0)
        relevant = pos_stats.get(pos, [])

        if not relevant or max_points == 0:
            df.loc[group.index, "Score"] = max_points / 2  # OL sin stats → valor neutro
            continue

        scores = pd.Series(0, index=group.index, dtype=float)

        for stat in relevant:
            if stat in df.columns:
                vals = pd.to_numeric(group[stat], errors="coerce").fillna(0)
                max_val, min_val = vals.max(), vals.min()
                if max_val > 0:
                    # Escalamos cada estadística a [min_ratio, 1]
                    scaled = (vals - min_val) / (max_val - min_val + 1e-6)
                    scaled = scaled * (1 - min_ratio) + min_ratio
                    scores += scaled * max_points / len(relevant)

        df.loc[group.index, "Score"] = scores

    df = df.sort_values("Score", ascending=False).reset_index(drop=True)
    df["Rank"] = df.index + 1
    return df

# ==============================
# Visualizaciones
# ==============================
plt.style.use("ggplot")

def plot_team(df, team):
    team_df = df[df["Team"] == team].sort_values("Score", ascending=False)
    if team_df.empty:
        print(f"No hay datos para {team}")
        return

    plt.figure(figsize=(14,7))
    bars = plt.bar(team_df["Player"], team_df["Score"], color="mediumseagreen", edgecolor="black")
    plt.title(f"Puntajes de jugadores - {team}", fontsize=16, weight="bold")
    plt.xlabel("Jugador")
    plt.ylabel("Puntaje")

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height,
                 f"{height:.1f}", ha="center", va="bottom", fontsize=9, weight="bold", rotation=90)

    plt.xticks(rotation=75, ha="right")
    plt.tight_layout()
    plt.show()

def plot_global(df):
    pos_avg = df.groupby("Position")["Score"].mean().sort_values(ascending=False)
    plt.figure(figsize=(10,6))
    pos_avg.plot(kind="bar", color="cornflowerblue", edgecolor="black")
    plt.title("Puntaje promedio por posición", fontsize=16, weight="bold")
    plt.ylabel("Puntos promedio")
    plt.tight_layout()
    plt.show()

    team_sum = df.groupby("Team")["Score"].sum().sort_values(ascending=False)
    plt.figure(figsize=(14,7))
    team_sum.plot(kind="bar", color="darkorange", edgecolor="black")
    plt.title("Puntaje total por equipo", fontsize=16, weight="bold")
    plt.ylabel("Puntos totales")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()

# ==============================
# Interfaz gráfica con selector
# ==============================
def team_selector_window(df):
    root = tk.Tk()
    root.title("Selector de equipo para visualización")

    frame = ttk.Frame(root, padding=10)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text="Selecciona un equipo:").grid(row=0, column=0, padx=5, pady=5)
    teams = sorted(df["Team"].dropna().unique())
    combo = ttk.Combobox(frame, values=teams, state="readonly", width=30)
    combo.grid(row=0, column=1, padx=5, pady=5)
    combo.set(teams[0])

    def show_team_plot():
        team = combo.get()
        plot_team(df, team)

    show_btn = ttk.Button(frame, text="Ver jugadores del equipo", command=show_team_plot)
    show_btn.grid(row=1, column=0, columnspan=2, pady=10)

    global_btn = ttk.Button(frame, text="Ver gráficos globales", command=lambda: plot_global(df))
    global_btn.grid(row=2, column=0, columnspan=2, pady=10)

    root.mainloop()

# ==============================
# MAIN DEMO
# ==============================
if __name__ == "__main__":
    # ⚡ Ejemplo de roster (esto viene de tu scraper real)
    roster_df = pd.DataFrame({
        "Player": ["Patrick Mahomes", "Travis Kelce", "Micah Parsons", "Justin Tucker"],
        "Team": ["Chiefs", "Chiefs", "Cowboys", "Ravens"],
        "Position": ["QB", "TE", "LB", "K"]
    })

    # ⚡ Ejemplo de stats (esto también viene de tu scraper real unificado)
    stats_df = pd.DataFrame({
        "Player": ["Patrick Mahomes", "Travis Kelce", "Micah Parsons", "Justin Tucker"],
        "Pass Yds": [4900, 0, 0, 0],
        "TD": [40, 10, 0, 0],
        "INT": [12, 0, 0, 0],
        "Rec Yds": [0, 1100, 0, 0],
        "Tackles": [0, 0, 85, 0],
        "Sacks": [0, 0, 14, 0],
        "FGM": [0, 0, 0, 32],
        "FGA": [0, 0, 0, 35]
    })

    # ⚡ Evaluación
    ranked = evaluate_players(roster_df, stats_df, points_map, pos_stats, min_ratio=0.3)

    print("\n=== Ranking Global (demo) ===")
    print(ranked[["Rank", "Player", "Team", "Position", "Score"]])

    # ⚡ Selector interactivo de equipo
    team_selector_window(ranked)
