# Location and Spatial Comparison Pipeline

**Status:** Draft module, version 1.0.0

## Purpose

Compare two or more locations using explicit coordinate reference systems, geodesic distance, initial bearing, compass orientation, relative direction, local offsets, and stated measurement uncertainty. Designed for public places, geographic datasets, facilities, infrastructure, maps, and locations the user is authorized to analyze.

This is a spatial comparison engine, not a person-tracking or surveillance system.

## Supported comparisons

- Coordinate validation and normalization (WGS84 latitude/longitude).
- Great-circle surface distance using the haversine formula.
- Initial bearing from origin to destination, normalized to 0–359.99 degrees.
- Eight- and sixteen-point compass directions.
- Relative north/south/east/west displacement and local east/north offsets.
- Pairwise comparison matrices and ordered multi-location comparisons.
- Coordinate uncertainty intervals based on stated horizontal accuracy radii.
- Optional elevation difference only when both elevations use a compatible vertical datum and units.
- Explicit treatment of antimeridian crossings and near-antipodal numerical edge cases.

## Pipeline

1. **Register comparison purpose** — define the geographic question and authorized dataset/source.
2. **Ingest locations** — retain label, coordinates, CRS, source, retrieval time, precision, and accuracy metadata.
3. **Validate** — reject invalid latitude/longitude, missing datum/CRS, and incompatible coordinate units; transform other CRSs through a vetted GIS adapter before calculation.
4. **Normalize** — represent coordinates in WGS84 decimal degrees; retain original values and transformation provenance.
5. **Calculate** — compute geodesic distance, initial bearing, compass sector, and local offsets.
6. **Quantify uncertainty** — if both locations have horizontal error radii, report a conservative distance interval; never imply false precision.
7. **Compare** — produce pairwise relations and sort only when the requested ordering is meaningful.
8. **Review** — flag low-quality coordinates, stale data, incompatible datums, or uncertainty that changes the directional classification.
9. **Publish** — include formulas, units, coordinate source, CRS, timestamp, precision, and limitations.

## Spatial semantics

- Bearing is directional: A→B is not the same as B→A.
- Initial bearing is measured clockwise from true north at the origin, not automatically magnetic north or a map's screen-up direction.
- Compass sectors are approximate summaries of a continuous bearing.
- Local east/north offsets are a local tangent-plane approximation; use an appropriate projected CRS or geodesic library for large areas and precision engineering.
- Straight-line distance is not driving, walking, flight-path, or travel time.
- Latitude/longitude do not establish altitude. Elevation comparisons require compatible vertical datums.
- A point coordinate is not a boundary, footprint, or proof of occupancy.

## Privacy and authorization

Default use is for public geographic features, public infrastructure, environmental/geospatial datasets, and locations the requester is authorized to compare. Do not use this module to derive, infer, or monitor a private person's home, routine, real-time whereabouts, or sensitive location history. Do not combine it with identity research to locate or track a person. Minimize precision and retain only what the approved purpose requires.

## Reference implementation

Pure Python, standard library only. It does not geocode addresses or fetch coordinates. A host may provide an approved geocoding/GIS adapter for public or authorized datasets; it must preserve source and CRS metadata.

Run tests:

```bash
python -m unittest discover -s modules/location-spatial-comparison/python -v
```
