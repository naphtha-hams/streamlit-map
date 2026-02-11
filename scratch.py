# python
from pathlib import Path
import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import functions


@st.cache_data
def load_shapefile(file_path):
    return gpd.read_file(file_path)


def _normalize_center(c):
    """Return [lat, lng] for various center representations or None."""
    if c is None:
        return None
    if isinstance(c, dict):
        # common keys returned by st_folium / Leaflet
        lat = c.get("lat") or c.get("latitude") or c.get("y")
        lng = c.get("lng") or c.get("lon") or c.get("longitude") or c.get("x")
        if lat is not None and lng is not None:
            return [lat, lng]
        # sometimes nested or different structure
        inner = c.get("center")
        if isinstance(inner, (list, tuple)):
            return list(inner)
    if isinstance(c, (list, tuple)):
        return list(c)
    return None


# Read shapefiles for air pollution risk
apr2023_df = load_shapefile("Web map data/Air pollution risk/2023/2023_air_pollution_risk.shp")
apr2022_df = load_shapefile("Web map data/Air pollution risk/2022/2022_air_pollution_risk.shp")
apr2021_df = load_shapefile("Web map data/Air pollution risk/2021/2021_Air_pollution_risk.shp")
apr2020_df = load_shapefile("Web map data/Air pollution risk/2020/2020_air_pollution_risk.shp")
apr2019_df = load_shapefile("Web map data/Air pollution risk/2019/2019_air_pollution_risk.shp")

# Read shapefile for monitoring stations
ms_df = load_shapefile("Web map data/Air pollution monitoring stations/CT_air_pollution_stations.shp")

# Read shapefile for SVI
svi_df = load_shapefile("Web map data/SVI/SVI_export.shp")

st.title("Cape Town Air Pollution & Social Vulnerability Index")

option = st.selectbox(
    "Choose an option:",
    [
        "Air pollution risk 2023",
        "Air pollution risk 2022",
        "Air pollution risk 2021",
        "Air pollution risk 2020",
        "Air pollution risk 2019",
        "Monitoring stations",
        "Social vulnerability index",
    ],
)

# persist map view between reruns
if "map_view" not in st.session_state:
    st.session_state["map_view"] = None

default_center = [-33.9249, 18.4241]
default_zoom = 9

saved = st.session_state.get("map_view")
initial_center = _normalize_center(saved.get("center")) if saved else default_center
initial_zoom = saved.get("zoom") if saved and (saved.get("zoom") is not None) else default_zoom

# create folium map using the preserved or default view
m = folium.Map(location=initial_center, zoom_start=initial_zoom, tiles="CartoDB positron")

# Inject CSS to hide the Ukrainian flag
m.get_root().html.add_child(
    folium.Element('<style> .leaflet-attribution-flag { display: none !important; } </style>')
)

# Only fit bounds when there is no saved view (first load or after reset)
if not st.session_state["map_view"]:
    m.fit_bounds([[-34.35834, 18.30722], [-33.471276, 19.005338]])

match option:
    case "Air pollution risk 2023":
        functions.air_pollution_risk(
            dataframe=apr2023_df, data_name="Combined_2", data_aliases="Air pollution risk:", map=m
        )
    case "Air pollution risk 2022":
        functions.air_pollution_risk(
            dataframe=apr2022_df, data_name="Combined_2", data_aliases="Air pollution risk:", map=m
        )
    case "Air pollution risk 2021":
        functions.air_pollution_risk(
            dataframe=apr2021_df, data_name="Combined_2", data_aliases="Air pollution risk:", map=m
        )
    case "Air pollution risk 2020":
        functions.air_pollution_risk(
            dataframe=apr2020_df, data_name="Combined_2", data_aliases="Air pollution risk:", map=m
        )
    case "Air pollution risk 2019":
        functions.air_pollution_risk(
            dataframe=apr2019_df, data_name="Combined_v", data_aliases="Air pollution risk:", map=m
        )
    case "Monitoring stations":
        functions.points(
            dataframe=ms_df, fields_name="Name", aliases="Monitoring station:", map=m
        )
    case "Social vulnerability index":
        functions.social_vul_index(
            dataframe=svi_df,
            data_name="SVI",
            data_alias="Social vulnerability index: ",
            map=m,
            ward_column="WARD_NAME",
            ward_alias="Ward:",
        )

# display map and capture returned center/zoom
map_state = st_folium(m, width=700, height=500)

# update session state with returned center/zoom (store normalized center as a list)
if map_state:
    center = map_state.get("center") or map_state.get("last_center")
    zoom = map_state.get("zoom") or map_state.get("last_zoom")
    norm_center = _normalize_center(center)
    if norm_center and (zoom is not None):
        st.session_state["map_view"] = {"center": norm_center, "zoom": zoom}

# optional: small control to reset saved view
if st.button("Reset map view"):
    st.session_state["map_view"] = None
