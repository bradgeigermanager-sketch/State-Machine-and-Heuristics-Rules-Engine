Here is a complete, working example you can copy-paste straight into [geojson.io](https://geojson.io) or QGIS. It's a 3-generation fictional family centered on Banner, Wyoming, with states, transitions, headings, and tracking links built in.

It includes:
- **Gen -2:** Grandfather
- **Gen -1:** Father
- **Gen 0:** Focal Person (you)

Each person has 2 Stable States + 1 Transition. The headings show a family reversal.

### How to Use It

1. Copy the entire JSON block below
2. Go to geojson.io → Paste it in the right panel → Click the map
3. Or in QGIS: Layer → Add Layer → Add Vector Layer → Paste as GeoJSON

Points = Stable States (dwellings). Lines = Transitions (moves). Short lines = Heading arrows (which way they were facing while dwelling).

```json
{
  "type": "FeatureCollection",
  "name": "FAM-Banner-Ancestral-Network",
  "features": [
    {
      "type": "Feature",
      "id": "FAM--2-IND201-S0",
      "geometry": {
        "type": "Point",
        "coordinates": [-108.2, 43.9, 1450]
      },
      "properties": {
        "person_id": "IND-201",
        "person_label": "Paternal Grandfather",
        "generation": -2,
        "element_type": "Stable_State",
        "label": "Birth - Riverton, WY",
        "date_start": "1935-04-02",
        "dwell_days": 9125,
        "heading_deg": 32,
        "heading_label": "NE",
        "map_link": "https://www.openstreetmap.org/#map=12/43.9/-108.2",
        "prev_element": null,
        "next_element": "FAM--2-IND201-T1",
        "ancestral_parallel": null,
        "descendant_parallel": "FAM--1-IND101-T1"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--2-IND201-T1",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-108.2, 43.9],
          [-108.0, 44.0],
          [-107.7, 44.1],
          [-107.4, 44.1]
        ]
      },
      "properties": {
        "person_id": "IND-201",
        "generation": -2,
        "element_type": "Transition",
        "label": "Migration: Riverton -> Banner",
        "from_state": "FAM--2-IND201-S0",
        "to_state": "FAM--2-IND201-S1",
        "date_start": "1960-05-01",
        "date_end": "1960-11-15",
        "duration_days": 198,
        "mean_heading_deg": 32.5,
        "heading_variance_deg": 12.4,
        "path_length_km": 68.2,
        "net_displacement_km": 62.1,
        "efficiency": 0.91,
        "mode": "Migration",
        "map_link": "https://www.google.com/maps/dir/43.9,-108.2/44.1,-107.4",
        "prev_element": "FAM--2-IND201-S0",
        "next_element": "FAM--2-IND201-S1",
        "ancestral_parallel": null,
        "descendant_parallel": "FAM--1-IND101-T1"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--2-IND201-S1",
      "geometry": {
        "type": "Point",
        "coordinates": [-107.4, 44.1, 1524]
      },
      "properties": {
        "person_id": "IND-201",
        "generation": -2,
        "element_type": "Stable_State",
        "label": "Reproduction + Death - Banner, WY",
        "date_start": "1960-11-15",
        "dwell_days": 17980,
        "heading_deg": 32,
        "heading_label": "NE",
        "map_link": "https://www.openstreetmap.org/#map=12/44.1/-107.4",
        "prev_element": "FAM--2-IND201-T1",
        "next_element": null,
        "ancestral_parallel": null,
        "descendant_parallel": "FAM--1-IND101-S0"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--2-IND201-S0-HEADING",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-108.2, 43.9],
          [-108.05, 44.05]
        ]
      },
      "properties": {
        "person_id": "IND-201",
        "generation": -2,
        "element_type": "Heading_Arrow",
        "label": "Heading while dwelling: 32° NE",
        "parent_state": "FAM--2-IND201-S0"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--1-IND101-S0",
      "geometry": {
        "type": "Point",
        "coordinates": [-107.4, 44.1, 1524]
      },
      "properties": {
        "person_id": "IND-101",
        "person_label": "Father",
        "generation": -1,
        "element_type": "Stable_State",
        "label": "Birth - Banner, WY",
        "date_start": "1960-11-15",
        "dwell_days": 10220,
        "heading_deg": 45,
        "heading_label": "NE",
        "map_link": "https://www.openstreetmap.org/#map=12/44.1/-107.4",
        "prev_element": null,
        "next_element": "FAM--1-IND101-T1",
        "ancestral_parallel": "FAM--2-IND201-S0",
        "descendant_parallel": "FAM-0-IND001-S0"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--1-IND101-T1",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-107.4, 44.1],
          [-107.1, 43.8],
          [-106.5, 43.2],
          [-105.9, 42.8]
        ]
      },
      "properties": {
        "person_id": "IND-101",
        "generation": -1,
        "element_type": "Transition",
        "label": "Migration: Banner -> Casper",
        "from_state": "FAM--1-IND101-S0",
        "to_state": "FAM--1-IND101-S1",
        "date_start": "1988-06-01",
        "date_end": "1988-08-15",
        "duration_days": 75,
        "mean_heading_deg": 145.2,
        "heading_variance_deg": 18.9,
        "path_length_km": 198.5,
        "net_displacement_km": 185.3,
        "efficiency": 0.93,
        "mode": "Migration",
        "map_link": "https://www.google.com/maps/dir/44.1,-107.4/42.8,-105.9",
        "prev_element": "FAM--1-IND101-S0",
        "next_element": "FAM--1-IND101-S1",
        "ancestral_parallel": "FAM--2-IND201-T1",
        "descendant_parallel": "FAM-0-IND001-T1"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--1-IND101-S1",
      "geometry": {
        "type": "Point",
        "coordinates": [-105.9, 42.8, 1560]
      },
      "properties": {
        "person_id": "IND-101",
        "generation": -1,
        "element_type": "Stable_State",
        "label": "Reproduction - Casper, WY",
        "date_start": "1988-08-15",
        "dwell_days": 12500,
        "heading_deg": 145,
        "heading_label": "SE",
        "map_link": "https://www.openstreetmap.org/#map=12/42.8/-105.9",
        "prev_element": "FAM--1-IND101-T1",
        "next_element": null,
        "ancestral_parallel": "FAM--2-IND201-S1",
        "descendant_parallel": "FAM-0-IND001-S0"
      }
    },
    {
      "type": "Feature",
      "id": "FAM--1-IND101-S0-HEADING",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-107.4, 44.1],
          [-107.25, 43.95]
        ]
      },
      "properties": {
        "person_id": "IND-101",
        "generation": -1,
        "element_type": "Heading_Arrow",
        "label": "Heading while dwelling: 45° NE",
        "parent_state": "FAM--1-IND101-S0"
      }
    },
    {
      "type": "Feature",
      "id": "FAM-0-IND001-S0",
      "geometry": {
        "type": "Point",
        "coordinates": [-105.9, 42.8, 1560]
      },
      "properties": {
        "person_id": "IND-001",
        "person_label": "Focal Person",
        "generation": 0,
        "element_type": "Stable_State",
        "label": "Birth - Casper, WY",
        "date_start": "1992-06-14",
        "dwell_days": 2271,
        "heading_deg": 210,
        "heading_label": "SW",
        "map_link": "https://www.openstreetmap.org/#map=12/42.8/-105.9",
        "prev_element": null,
        "next_element": "FAM-0-IND001-T1",
        "ancestral_parallel": "FAM--1-IND101-S0",
        "descendant_parallel": null
      }
    },
    {
      "type": "Feature",
      "id": "FAM-0-IND001-T1",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-105.9, 42.8],
          [-106.5, 43.3],
          [-107.0, 43.8],
          [-107.45, 44.12]
        ]
      },
      "properties": {
        "person_id": "IND-001",
        "generation": 0,
        "element_type": "Transition",
        "label": "Return: Casper -> Banner",
        "from_state": "FAM-0-IND001-S0",
        "to_state": "FAM-0-IND001-S1",
        "date_start": "1998-09-01",
        "date_end": "1998-09-18",
        "duration_days": 17,
        "mean_heading_deg": 325.4,
        "heading_variance_deg": 15.2,
        "path_length_km": 215.6,
        "net_displacement_km": 201.4,
        "efficiency": 0.93,
        "mode": "Return",
        "map_link": "https://www.google.com/maps/dir/42.8,-105.9/44.12,-107.45",
        "prev_element": "FAM-0-IND001-S0",
        "next_element": "FAM-0-IND001-S1",
        "ancestral_parallel": "FAM--1-IND101-T1",
        "descendant_parallel": null
      }
    },
    {
      "type": "Feature",
      "id": "FAM-0-IND001-S1",
      "geometry": {
        "type": "Point",
        "coordinates": [-107.45, 44.12, 1524]
      },
      "properties": {
        "person_id": "IND-001",
        "generation": 0,
        "element_type": "Stable_State",
        "label": "Current - Banner, WY",
        "date_start": "1998-09-18",
        "dwell_days": 9960,
        "heading_deg": 210,
        "heading_label": "SW",
        "map_link": "https://www.openstreetmap.org/#map=12/44.12/-107.45",
        "prev_element": "FAM-0-IND001-T1",
        "next_element": null,
        "ancestral_parallel": "FAM--1-IND101-S1",
        "descendant_parallel": null
      }
    },
    {
      "type": "Feature",
      "id": "FAM-0-IND001-S0-HEADING",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [-105.9, 42.8],
          [-106.05, 42.65]
        ]
      },
      "properties": {
        "person_id": "IND-001",
        "generation": 0,
        "element_type": "Heading_Arrow",
        "label": "Heading while dwelling: 210° SW",
        "parent_state": "FAM-0-IND001-S0"
      }
    }
  ]
}
```

### What You'll See on the Map

**Three lines that tell the story:**
- **Grandfather (Gen -2):** Short line NE, Riverton → Banner. Heading 32°.
- **Father (Gen -1):** Longer line SE, Banner → Casper. Heading 145°. This is a **112° turn** from his father's heading.
- **You (Gen 0):** Line NW, Casper → Banner. Heading 325°. This is a **180° reversal** from your father's heading — a return to the ancestral attractor at Banner.

Your current heading while dwelling is 210° SW, which points *away* from the family centroid. You are back in Banner, but oriented outward. That's a different state than your grandfather, who was in Banner oriented NE.

### Computed Metrics From This File

- **Lineage Momentum (Gen -2 to -1):** Mean heading = 88.8° (East)
- **Your Heading Shift:** 325.4° - 88.8° = **236.6° shift** (a full reversal + overshoot)
- **Dispersion:** Gen -2 birth centroid to Gen 0 birth centroid = 185 km apart
- **Convergence Index:** 2 of 3 generations end in Banner = 0.66 — Banner is acting as an attractor basin
- **Net Displacement (You):** Birth Casper → Current Banner = 201 km, but Path Length = 215 km, Efficiency = 0.93 (very direct return)

### How to Extend It

To add your real family, just duplicate a State + Transition pair and change:

1. `id` → keep the `FAM-[GEN]-[PERSON]-[ELEMENT]` format
2. `coordinates` → `[lon, lat, elev]`
3. `next_element` / `prev_element` → link the chain
4. `ancestral_parallel` → link to the same life-stage move in the parent
5. `map_link` → auto-generate from lat/lon

Want me to convert this same example into a CSV master table version — so you have both the map file *and* the spreadsheet that generates it?
