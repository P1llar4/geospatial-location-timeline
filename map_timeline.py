"""Build an interactive location timeline from Takeout JSON, CSV or Excel records."""
import argparse
import json
from pathlib import Path

import folium
import pandas as pd
from branca.element import MacroElement, Template
from folium.plugins import HeatMap, MarkerCluster


def read_takeout(source):
    with source.open(encoding="utf-8-sig") as stream:
        payload = json.load(stream)
    if not isinstance(payload, dict) or not isinstance(payload.get("locations"), list):
        raise ValueError("Expected a Takeout JSON object containing a locations array")
    rows = []
    for record in payload["locations"]:
        if not isinstance(record, dict):
            record = {}
        stamp = record.get("timestamp")
        if stamp is None:
            millis = pd.to_numeric(record.get("timestampMs"), errors="coerce")
            stamp = pd.to_datetime(millis, unit="ms", utc=True, errors="coerce")
        coords = []
        for key in ("latitudeE7", "longitudeE7"):
            value = record.get(key)
            coords.append(value / 10_000_000 if type(value) is int else None)
        rows.append((stamp, *coords, record.get("accuracy")))
    return pd.DataFrame(rows, columns=["Timestamp", "Latitude", "Longitude", "Accuracy"])


def load_points(source, max_accuracy=None):
    suffix = source.suffix.lower()
    readers = {".json": read_takeout, ".xlsx": pd.read_excel, ".csv": pd.read_csv}
    if suffix not in readers:
        raise ValueError("Expected a .json, .xlsx or .csv input file")
    data = readers[suffix](source)
    input_count = len(data)
    if max_accuracy is not None:
        if max_accuracy < 0 or "Accuracy" not in data.columns:
            raise ValueError("Accuracy filtering requires an Accuracy field and nonnegative limit")
        accuracy = pd.to_numeric(data["Accuracy"], errors="coerce")
        data = data.loc[accuracy.between(0, max_accuracy)]
    columns = ["Timestamp", "Latitude", "Longitude"]
    missing = set(columns) - set(data.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    data = data[columns].copy()
    data["Timestamp"] = pd.to_datetime(data["Timestamp"], utc=True, errors="coerce", format="mixed")
    for field in ["Latitude", "Longitude"]:
        data[field] = pd.to_numeric(data[field], errors="coerce")
    valid = data["Timestamp"].notna() & data["Latitude"].between(-90, 90) & data["Longitude"].between(-180, 180)
    points = data.loc[valid]
    if suffix == ".json":
        points = points.drop_duplicates()
    points = points.sort_values("Timestamp", kind="stable")
    if points.empty:
        raise ValueError("No valid timestamped coordinates")
    return points, input_count - len(points)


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
    parser.add_argument("--max-accuracy", type=int, metavar="METERS", help="Require reported accuracy within this radius")
    args = parser.parse_args()
    points, skipped = load_points(args.source, args.max_accuracy)
    build_map(points).save(str(args.output))
    print(f"Saved {args.output} with {len(points)} observations ({skipped} skipped).")
