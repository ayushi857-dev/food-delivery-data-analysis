import json
from pathlib import Path

def markdown(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True)
    }

def code(text):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True)
    }

cells = [
markdown("""# Week 3: Food Delivery Data Visualization and Interpretation

This notebook explores food delivery duration through five visualizations. It uses Python, Pandas, NumPy, Matplotlib and Seaborn.
"""),

code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set_theme(style="whitegrid", palette="Set2")

df = pd.read_csv("../data/processed/cleaned_food_delivery.csv")
output_folder = Path("../visualizations")
output_folder.mkdir(parents=True, exist_ok=True)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)
display(df.head())
"""),

markdown("""## 1. Delivery Duration Distribution

A histogram helps understand how delivery durations are distributed across the dataset.
"""),

code("""plt.figure(figsize=(12, 6))
sns.histplot(
    data=df,
    x="Time_taken (min)",
    bins=25,
    kde=True,
    color="#8B5CF6",
    edgecolor="white"
)
plt.title("Food Delivery Duration Distribution", fontsize=17, fontweight="bold")
plt.xlabel("Delivery Duration (Minutes)")
plt.ylabel("Number of Deliveries")
plt.tight_layout()
plt.savefig(output_folder / "01_delivery_duration_distribution.png", dpi=300)
plt.show()

q1 = df["Time_taken (min)"].quantile(0.25)
q3 = df["Time_taken (min)"].quantile(0.75)
upper = q3 + 1.5 * (q3 - q1)
outliers = (df["Time_taken (min)"] > upper).sum()

print(f"Interpretation: The middle 50% of deliveries take between {q1:.1f} and {q3:.1f} minutes.")
print(f"There are {outliers} observations above the upper IQR boundary.")
print("Limitation: The histogram shows the distribution but does not explain the reasons for longer deliveries.")
"""),

markdown("""## 2. Traffic Conditions vs Delivery Duration

This bar chart compares median delivery duration across traffic categories. The number of deliveries in each category is also displayed.
"""),

code("""traffic_summary = df.groupby("Road_traffic_density")["Time_taken (min)"].agg(
    median="median", count="count"
).sort_values("median", ascending=False)

display(traffic_summary)

plt.figure(figsize=(11, 6))
bars = plt.bar(
    traffic_summary.index.astype(str),
    traffic_summary["median"],
    color=["#FF6B6B", "#FFB84C", "#4DABF7", "#9775FA"][:len(traffic_summary)]
)
for bar, count in zip(bars, traffic_summary["count"]):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
             f'{bar.get_height():.1f} min\\n(n={count})',
             ha="center", va="bottom", fontsize=9)
plt.title("Median Delivery Duration Across Traffic Conditions", fontsize=16, fontweight="bold")
plt.xlabel("Road Traffic Density")
plt.ylabel("Median Delivery Duration (Minutes)")
plt.tight_layout()
plt.savefig(output_folder / "02_traffic_comparison.png", dpi=300)
plt.show()

highest = traffic_summary["median"].idxmax()
lowest = traffic_summary["median"].idxmin()
print(f"Interpretation: {highest} has the highest median delivery duration ({traffic_summary.loc[highest, 'median']:.1f} minutes).")
print(f"{lowest} has the lowest median ({traffic_summary.loc[lowest, 'median']:.1f} minutes).")
print("Limitation: Different group sizes and other factors may influence these comparisons.")
traffic_summary.to_csv(output_folder / "traffic_summary.csv")
"""),

markdown("""## 3. Weather Conditions vs Delivery Duration

This chart compares average delivery duration under different weather conditions.
"""),

code("""weather_summary = df.groupby("Weather_conditions")["Time_taken (min)"].agg(
    mean="mean", count="count"
).sort_values("mean", ascending=False)

display(weather_summary)

plt.figure(figsize=(12, 6))
bars = plt.bar(
    weather_summary.index.astype(str),
    weather_summary["mean"],
    color=sns.color_palette("Set2", len(weather_summary))
)
for bar in bars:
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
             f'{bar.get_height():.1f} min',
             ha="center", va="bottom", fontsize=9)
plt.title("Average Delivery Duration Across Weather Conditions", fontsize=16, fontweight="bold")
plt.xlabel("Weather Conditions")
plt.ylabel("Average Delivery Duration (Minutes)")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(output_folder / "03_weather_comparison.png", dpi=300)
plt.show()

highest = weather_summary["mean"].idxmax()
lowest = weather_summary["mean"].idxmin()
print(f"Interpretation: {highest} has the highest average delivery duration ({weather_summary.loc[highest, 'mean']:.1f} minutes).")
print(f"{lowest} has the lowest average ({weather_summary.loc[lowest, 'mean']:.1f} minutes).")
print("Limitation: Average values can be affected by extreme observations and do not prove that weather caused delays.")
weather_summary.to_csv(output_folder / "weather_summary.csv")
"""),

markdown("""## 4. Delivery Distance vs Delivery Duration

Approximate straight-line distance is calculated from restaurant and delivery coordinates using the Haversine formula. It is not the actual road distance.
"""),

code("""lat1 = np.radians(df["Restaurant_latitude"])
lon1 = np.radians(df["Restaurant_longitude"])
lat2 = np.radians(df["Delivery_location_latitude"])
lon2 = np.radians(df["Delivery_location_longitude"])

valid = (
    df["Restaurant_latitude"].between(-90, 90)
    & df["Delivery_location_latitude"].between(-90, 90)
    & df["Restaurant_longitude"].between(-180, 180)
    & df["Delivery_location_longitude"].between(-180, 180)
)

a = (
    np.sin((lat2 - lat1) / 2) ** 2
    + np.cos(lat1) * np.cos(lat2)
    * np.sin((lon2 - lon1) / 2) ** 2
)

df["Delivery_distance_km"] = np.nan
df.loc[valid, "Delivery_distance_km"] = (
    2 * 6371 * np.arcsin(np.sqrt(a[valid]))
)

distance_data = df[["Delivery_distance_km", "Time_taken (min)"]].replace(
    [np.inf, -np.inf], np.nan
).dropna()

plt.figure(figsize=(12, 7))
points = plt.scatter(
    distance_data["Delivery_distance_km"],
    distance_data["Time_taken (min)"],
    c=distance_data["Time_taken (min)"],
    cmap="viridis",
    alpha=0.65,
    s=35
)
plt.colorbar(points, label="Delivery Duration (Minutes)")
plt.title("Delivery Distance vs Delivery Duration", fontsize=16, fontweight="bold")
plt.xlabel("Approximate Straight-line Distance (Kilometers)")
plt.ylabel("Delivery Duration (Minutes)")
plt.tight_layout()
plt.savefig(output_folder / "04_distance_vs_duration.png", dpi=300)
plt.show()

correlation = distance_data.corr().iloc[0, 1]
strength = "weak" if abs(correlation) < 0.3 else ("moderate" if abs(correlation) < 0.7 else "strong")
print(f"Interpretation: The correlation is {correlation:.3f}, indicating a {strength} linear relationship.")
print("Limitation: Straight-line distance does not represent road routes, and correlation does not establish causation.")
"""),

markdown("""## 5. Vehicle Type Comparison

A box plot compares the median, interquartile range and outliers of delivery duration across vehicle types.
"""),

code("""vehicle_summary = df.groupby("Type_of_vehicle")["Time_taken (min)"].agg(
    median="median", mean="mean", count="count"
).round(2)

display(vehicle_summary)

plt.figure(figsize=(12, 7))
sns.boxplot(
    data=df,
    x="Type_of_vehicle",
    y="Time_taken (min)",
    hue="Type_of_vehicle",
    palette="Set2",
    legend=False,
    showfliers=True
)
plt.title("Delivery Duration Across Vehicle Types", fontsize=16, fontweight="bold")
plt.xlabel("Vehicle Type")
plt.ylabel("Delivery Duration (Minutes)")
plt.tight_layout()
plt.savefig(output_folder / "05_vehicle_comparison.png", dpi=300)
plt.show()

highest = vehicle_summary["median"].idxmax()
lowest = vehicle_summary["median"].idxmin()
print(f"Interpretation: {highest} has the highest median delivery duration ({vehicle_summary.loc[highest, 'median']:.1f} minutes).")
print(f"{lowest} has the lowest median ({vehicle_summary.loc[lowest, 'median']:.1f} minutes).")
print("Limitation: Vehicle comparisons do not control for distance, traffic or weather conditions.")
vehicle_summary.to_csv(output_folder / "vehicle_summary.csv")
"""),

markdown("""## Conclusion

These visualizations explore delivery duration patterns across traffic, weather, distance and vehicle categories. The results describe associations in this dataset and should not be interpreted as proof of cause and effect.
""")
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

path = Path("notebooks/03_visualization.ipynb")
path.parent.mkdir(parents=True, exist_ok=True)

with path.open("w", encoding="utf-8") as f:
    json.dump(notebook, f, ensure_ascii=False, indent=2)

with path.open("r", encoding="utf-8") as f:
    json.load(f)

print("SUCCESS: Valid Jupyter Notebook created!")
print("File:", path.resolve())
print("Size:", path.stat().st_size, "bytes")
print("Cells:", len(cells))
