"""WGS84 point comparison: distance, initial bearing, compass sector and offsets.

No geocoding, network access, person tracking, or location history collection.
"""
from dataclasses import dataclass, asdict
from math import asin, atan2, cos, degrees, hypot, radians, sin, sqrt
from typing import Optional, Tuple

EARTH_MEAN_RADIUS_M = 6_371_008.8
COMPASS_16 = (
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
)


@dataclass(frozen=True)
class Location:
    label: str
    latitude: float
    longitude: float
    crs: str = "EPSG:4326"
    horizontal_accuracy_m: Optional[float] = None
    source: Optional[str] = None
    observed_at: Optional[str] = None
    elevation_m: Optional[float] = None
    vertical_datum: Optional[str] = None

    def validate(self) -> None:
        if not self.label.strip():
            raise ValueError("Location label is required.")
        if self.crs != "EPSG:4326":
            raise ValueError("Coordinates must be transformed to EPSG:4326 before comparison.")
        if not (-90 <= self.latitude <= 90):
            raise ValueError("Latitude must be between -90 and 90 degrees.")
        if not (-180 <= self.longitude <= 180):
            raise ValueError("Longitude must be between -180 and 180 degrees.")
        if self.horizontal_accuracy_m is not None and self.horizontal_accuracy_m < 0:
            raise ValueError("Horizontal accuracy radius cannot be negative.")
        if (self.elevation_m is None) != (self.vertical_datum is None):
            raise ValueError("Elevation and its vertical datum must be supplied together.")


def _normalize_degrees(value: float) -> float:
    return value % 360.0


def compass_direction(bearing_deg: float) -> str:
    return COMPASS_16[int((_normalize_degrees(bearing_deg) + 11.25) // 22.5) % 16]


def compare_locations(origin: Location, destination: Location) -> dict:
    origin.validate()
    destination.validate()

    lat1, lat2 = radians(origin.latitude), radians(destination.latitude)
    dlat = lat2 - lat1
    dlon_deg = ((destination.longitude - origin.longitude + 180) % 360) - 180
    dlon = radians(dlon_deg)

    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    a = min(1.0, max(0.0, a))
    central_angle = 2 * asin(sqrt(a))
    distance = EARTH_MEAN_RADIUS_M * central_angle

    if distance < 1e-8:
        bearing = None
        direction = "same_location_within_numeric_tolerance"
        east = 0.0
        north = 0.0
    else:
        y = sin(dlon) * cos(lat2)
        x = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(dlon)
        bearing = _normalize_degrees(degrees(atan2(y, x)))
        direction = compass_direction(bearing)
        # Local tangent-plane approximation at origin.
        east = EARTH_MEAN_RADIUS_M * dlon * cos((lat1 + lat2) / 2)
        north = EARTH_MEAN_RADIUS_M * dlat

    uncertainty = None
    if origin.horizontal_accuracy_m is not None and destination.horizontal_accuracy_m is not None:
        radius = origin.horizontal_accuracy_m + destination.horizontal_accuracy_m
        uncertainty = {
            "minimum_distance_m": max(0.0, distance - radius),
            "maximum_distance_m": distance + radius,
            "method": "conservative_sum_of_horizontal_accuracy_radii",
        }

    elevation_difference = None
    if (
        origin.elevation_m is not None
        and destination.elevation_m is not None
        and origin.vertical_datum == destination.vertical_datum
    ):
        elevation_difference = destination.elevation_m - origin.elevation_m

    return {
        "origin": origin.label,
        "destination": destination.label,
        "crs": "EPSG:4326",
        "distance_m": distance,
        "distance_km": distance / 1000.0,
        "initial_bearing_true_north_deg": bearing,
        "compass_direction_16_point": direction,
        "local_offset_east_m": east,
        "local_offset_north_m": north,
        "horizontal_uncertainty": uncertainty,
        "elevation_difference_m": elevation_difference,
        "elevation_comparison_note": (
            "Compared using shared vertical datum."
            if elevation_difference is not None
            else "Not compared; compatible elevation and vertical datum were not both supplied."
        ),
        "limitations": [
            "Distance is geodesic surface distance, not route distance or travel time.",
            "Bearing is initial true-north bearing, not magnetic bearing.",
            "Local offsets are an approximation and are unsuitable for large-area precision surveying.",
            "Coordinates and uncertainty are only as reliable as their source metadata.",
        ],
    }


def pairwise_comparisons(locations: Tuple[Location, ...]) -> list:
    if len(locations) < 2:
        raise ValueError("At least two locations are required.")
    labels = [item.label for item in locations]
    if len(set(labels)) != len(labels):
        raise ValueError("Location labels must be unique.")
    return [
        compare_locations(locations[i], locations[j])
        for i in range(len(locations))
        for j in range(i + 1, len(locations))
    ]
