import unittest
from math import isclose

from spatial_compare import (
    Location, compass_direction, compare_locations, pairwise_comparisons,
)


class SpatialComparisonTests(unittest.TestCase):
    def test_eastward_equatorial_bearing(self):
        result = compare_locations(Location("A", 0, 0), Location("B", 0, 1))
        self.assertTrue(isclose(result["initial_bearing_true_north_deg"], 90.0, abs_tol=1e-8))
        self.assertEqual(result["compass_direction_16_point"], "E")
        self.assertTrue(110_000 < result["distance_m"] < 112_000)

    def test_reverse_bearing_is_opposite(self):
        ab = compare_locations(Location("A", 0, 0), Location("B", 0, 1))
        ba = compare_locations(Location("B", 0, 1), Location("A", 0, 0))
        self.assertTrue(isclose(ba["initial_bearing_true_north_deg"], 270.0, abs_tol=1e-8))

    def test_same_location_has_no_defined_bearing(self):
        result = compare_locations(Location("A", 10, 20), Location("B", 10, 20))
        self.assertIsNone(result["initial_bearing_true_north_deg"])
        self.assertEqual(result["distance_m"], 0.0)

    def test_antimeridian_short_path(self):
        result = compare_locations(Location("A", 0, 179.5), Location("B", 0, -179.5))
        self.assertLess(result["distance_km"], 120)

    def test_uncertainty_interval(self):
        a = Location("A", 0, 0, horizontal_accuracy_m=10)
        b = Location("B", 0, 1, horizontal_accuracy_m=20)
        uncertainty = compare_locations(a, b)["horizontal_uncertainty"]
        self.assertEqual(uncertainty["maximum_distance_m"] - uncertainty["minimum_distance_m"], 60)

    def test_invalid_latitude_rejected(self):
        with self.assertRaises(ValueError):
            compare_locations(Location("A", 91, 0), Location("B", 0, 0))

    def test_mixed_crs_rejected_until_transformed(self):
        with self.assertRaises(ValueError):
            compare_locations(Location("A", 0, 0, crs="EPSG:3857"), Location("B", 1, 1))

    def test_elevation_requires_matching_vertical_datum(self):
        a = Location("A", 0, 0, elevation_m=100, vertical_datum="NAVD88")
        b = Location("B", 0, 1, elevation_m=120, vertical_datum="EGM96")
        self.assertIsNone(compare_locations(a, b)["elevation_difference_m"])

    def test_elevation_compared_when_datum_matches(self):
        a = Location("A", 0, 0, elevation_m=100, vertical_datum="NAVD88")
        b = Location("B", 0, 1, elevation_m=120, vertical_datum="NAVD88")
        self.assertEqual(compare_locations(a, b)["elevation_difference_m"], 20)

    def test_compass_sector_wraps(self):
        self.assertEqual(compass_direction(360), "N")
        self.assertEqual(compass_direction(11.24), "N")
        self.assertEqual(compass_direction(11.25), "NNE")

    def test_pairwise_comparison_count(self):
        locations = (Location("A", 0, 0), Location("B", 0, 1), Location("C", 1, 0))
        self.assertEqual(len(pairwise_comparisons(locations)), 3)

    def test_duplicate_labels_rejected(self):
        with self.assertRaises(ValueError):
            pairwise_comparisons((Location("same", 0, 0), Location("same", 1, 1)))


if __name__ == "__main__":
    unittest.main()
