# Offline basemap provenance

- Layer: **Natural Earth 1:50m land polygons**, original `ne_50m_land.zip`.
- Primary upstream source: `https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip`.
- Publisher: [Natural Earth](https://www.naturalearthdata.com/downloads/50m-physical-vectors/), supported by NACIS, [public domain](https://www.naturalearthdata.com/about/terms-of-use/).
- Raw original archive: `../../data/ne_50m_land_source.zip`, preserved separately for reproducibility.
- Raw archive SHA-256: `0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162`.
- Browser layer: `land.geojson`, mechanically converted from the original shapefile with GDAL `ogr2ogr`, retaining geometry, coordinate precision ~0.0001°; it is a **generalized low-resolution real coastline**, not a satellite image or high-resolution hazard map.
- Derived GeoJSON SHA-256: `98853fdd73be9ac1ca202c28873dfdf09a712250d2117f3214d17949ae161850`.
- Reproduction command: `ogr2ogr -f GeoJSON -lco COORDINATE_PRECISION=4 land.geojson /vsizip//ABS/PATH/ne_50m_land_source.zip ne_50m_land` (replace `/ABS/PATH` with the actual source directory; GDAL/OGR required).
- Event marker position: coordinates from the inspected USGS GeoJSON snapshot, independent of the basemap. The marker does not describe location uncertainty or a footprint of shaking.
- This map is for event geographic context. At high zoom, 1:50m generalized geography may omit small islands and small coastal features; zoom display does not increase geographic dataset resolution.
