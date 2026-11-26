# Interactive Geospatial Timeline & Location History Mapping

In January 2026, Kadi used Bash and Python in Termux on a Samsung Galaxy A16 5G to explore location-history exports. A recovered Excel-based analysis centered a Folium heatmap on the observations. This portfolio edition includes a raw Takeout parser and a reproducible example with fictional coordinates.

## From raw export to map

Run this command after installing the dependencies below:

```sh
python map_timeline.py samples/takeout.json --max-accuracy 50
```

The parser reads the classic Takeout `locations` array, divides integer E7 coordinates by ten million, and accepts ISO timestamps or epoch milliseconds. The optional accuracy limit excludes observations with missing accuracy or an uncertainty radius greater than the chosen number of meters. Exact timestamp-coordinate duplicates collapse into one observation; a return to the same place on a different day remains on the timeline.

The fixture contains five records. With the 50-meter filter, three appear on the map: one duplicate and one low-precision record are skipped. The JSON reader loads the export into memory, so the practical size limit depends on the device. The generated HTML can be copied to another device and opened in a browser with internet access.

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

Supply CSV or XLSX with columns `Timestamp`, `Latitude`, and `Longitude`. Excel input uses the first worksheet. Use ISO 8601 timestamps with offsets; timestamps without offsets are interpreted as UTC. Invalid coordinates and timestamps are skipped and counted. The generated HTML embeds the coordinates, so only publish maps made with shareable data.
