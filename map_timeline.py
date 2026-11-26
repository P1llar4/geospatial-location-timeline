"""Build an interactive location timeline from normalized CSV or Excel records."""
import argparse
from pathlib import Path

import folium
import pandas as pd
from branca.element import MacroElement, Template
from folium.plugins import HeatMap, MarkerCluster


def load_points(source):
    reader = pd.read_excel if source.suffix.lower() == ".xlsx" else pd.read_csv
    data = reader(source)
    columns = ["Timestamp", "Latitude", "Longitude"]
    missing = set(columns) - set(data.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    data = data[columns].copy()
    data["Timestamp"] = pd.to_datetime(data["Timestamp"], utc=True, errors="coerce", format="mixed")
    for field in ["Latitude", "Longitude"]:
        data[field] = pd.to_numeric(data[field], errors="coerce")
    valid = data["Timestamp"].notna() & data["Latitude"].between(-90, 90) & data["Longitude"].between(-180, 180)
    points = data.loc[valid].sort_values("Timestamp", kind="stable")
    if points.empty:
        raise ValueError("No valid timestamped coordinates")
    return points, len(data) - len(points)


def build_map(df):
    # Adapted from the archived Excel/Folium project.
    m = folium.Map(location=[df["Latitude"].mean(), df["Longitude"].mean()], zoom_start=11)
    coordinates = df[["Latitude", "Longitude"]].values.tolist()
    density = HeatMap(coordinates, radius=15, name="Point density").add_to(m)
    markers = MarkerCluster(name="Timestamped observations").add_to(m)
    route = folium.PolyLine(coordinates, color="#264d89", name="Chronological route").add_to(m)
    observations = [
        [row.Timestamp.isoformat(), row.Latitude, row.Longitude]
        for row in df.itertuples(index=False)
    ]
    date_filter = MacroElement()
    date_filter._template = Template(Path(__file__).with_name("date_filter.js.j2").read_text())
    date_filter.observations = observations
    date_filter.markers = markers
    date_filter.route = route
    date_filter.density = density
    m.fit_bounds(m.get_bounds(), max_zoom=15)
    folium.LayerControl(collapsed=False).add_to(m)
    date_filter.add_to(m)
    return m


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=Path(__file__).parent / "samples" / "locations.csv")
    parser.add_argument("--output", type=Path, default=Path("kadi_interactive_map.html"))
    args = parser.parse_args()
    points, skipped = load_points(args.source)
    build_map(points).save(str(args.output))
    print(f"Saved {args.output} with {len(points)} observations ({skipped} skipped).")
