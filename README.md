# Interactive Geospatial Timeline & Location History Mapping

A Python and Folium portfolio project for exploring timestamped observations on a map. The January 2026 Termux workflow read an Excel workbook, centered the map on the mean coordinates, and rendered a density heatmap. This edition adapts that recovered mapping code and adds a chronological route, clustered timestamp markers, and a synthetic CSV example.

## View the example

Download [the example map](demo.html) using GitHub's **Download raw file** button and open it in a browser. It includes four fictional observations near Paris across two UTC dates. Use the date selector to show all observations or a single day. The markers, route, and heatmap update together. The route connects observations in time order; it does not reconstruct streets traveled. The heatmap shows observation density, not time spent at a location. The HTML loads map tiles and JavaScript from the internet.

## Run locally

With Python 3.10 or newer, from the repository root:

```sh
python -m pip install -r requirements.txt
python map_timeline.py
```

Open `kadi_interactive_map.html`. The example rows deliberately arrive out of order. Hover over a marker for its UTC time and use the layer control to explore the route or density.

## Bring your own normalized data

```sh
python map_timeline.py private/locations.xlsx --output private/map.html
```

Supply CSV or XLSX with columns `Timestamp`, `Latitude`, and `Longitude`. Excel input uses the first worksheet. Normalize Google Takeout records to these columns first. Use ISO 8601 timestamps with offsets; timestamps without offsets are interpreted as UTC. Invalid coordinates and timestamps are skipped and counted. The generated HTML embeds the coordinates, so only publish maps made with shareable data.
