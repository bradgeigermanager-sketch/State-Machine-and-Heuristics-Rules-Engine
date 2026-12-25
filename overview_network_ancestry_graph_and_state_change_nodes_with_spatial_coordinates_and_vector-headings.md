Now we connect the abstract model to actual maps. This is where the hierarchy becomes *navigable* — every state, transition, and ancestor becomes a clickable, trackable link.

Think of it as three layers that cross-reference each other:

**Layer 1: The Data** (your points, headings, transitions)
**Layer 2: The Map** (where those points render)
**Layer 3: The Link** (how you jump from a person → to a state → to a map → to the next ancestor)

### 1. The Cross-Reference Key

Everything needs one stable ID that works across all three layers. Without this, maps and genealogy drift apart.

Use this format:

```
[NETWORK]-[GENERATION]-[PERSON]-[ELEMENT]
```

Example:
- `FAM-0-IND001-S0` = Focal person, Generation 0, Stable State 0
- `FAM-0-IND001-T1` = Same person, Transition 1
- `FAM--1-IND101-S0` = Mother, Generation -1, Stable State 0

That ID becomes the foreign key. It appears in your spreadsheet, in your GeoJSON, and in the URL.

### 2. Mapping Format: GeoJSON

GeoJSON is the best cross-reference format because it stores geometry + properties + links in one file. This is how your model maps.

**Template: STATE as a Point Feature**

```json
{
  "type": "Feature",
  "id": "FAM-0-IND001-S0",
  "geometry": {
    "type": "Point",
    "coordinates": [-107.4567, 44.1234, 1524]
  },
  "properties": {
    "person_id": "IND-001",
    "generation": 0,
    "element_type": "Stable_State",
    "label": "Birth - Banner, WY",
    "heading_deg": 180,
    "dwell_days": 2271,
    "date_start": "1992-06-14",
    "tracking_link": "https://www.openstreetmap.org/#map=12/44.1234/-107.4567",
    "prev_transition": null,
    "next_transition": "FAM-0-IND001-T1",
    "ancestor_link": "FAM--1-IND101-S2",
    "descendant_link": null
  }
}
```

Note the `coordinates` order is **[lon, lat, elev]** in GeoJSON, not lat/lon. That's critical.

**Template: TRANSITION as a LineString Feature**

A transition is NOT a straight line between A and B. It's the *actual path*, with as many intermediate points as you have quantity for.

```json
{
  "type": "Feature",
  "id": "FAM-0-IND001-T1",
  "geometry": {
    "type": "LineString",
    "coordinates": [
      [-107.4567, 44.1234],
      [-106.8234, 43.5678],
      [-105.9123, 42.8912],
      [-104.5678, 41.1234]
    ]
  },
  "properties": {
    "person_id": "IND-001",
    "element_type": "Transition",
    "label": "Move: Banner -> Cheyenne",
    "from_state": "FAM-0-IND001-S0",
    "to_state": "FAM-0-IND001-S1",
    "mean_heading_deg": 167.2,
    "heading_variance": 42.5,
    "path_length_km": 612.4,
    "net_displacement_km": 398.1,
    "duration_days": 17,
    "mode": "Migration",
    "tracking_link": "https://www.google.com/maps/dir/44.1234,-107.4567/41.1234,-104.5678"
  }
}
```

With this, your whole ancestral network becomes one `FeatureCollection` — points for dwellings, lines for transitions, all linked by ID.

### 3. Tracking Links: Three Types

You need three kinds of links, not one.

**A) Map Link (Where)**
Opens the exact coordinate in a mapper.

Format:

```
OSM: https://www.openstreetmap.org/#map={zoom}/{lat}/{lon}
Google Maps: https://www.google.com/maps/search/?api=1&query={lat},{lon}
Google Earth: https://earth.google.com/web/search/{lat},{lon}
```

For a transition, use a directions link:

```
https://www.google.com/maps/dir/{lat1},{lon1}/{lat2},{lon2}
```

**B) Genealogy Link (Who)**
Jumps from a state to the person, and from that person to their precedent/descendant.

```
Person Page: /network/FAM/person/IND-001
Precedent: /network/FAM/person/IND-001#parents
Descendant: /network/FAM/person/IND-001#children
State: /network/FAM/person/IND-001#state-S0
```

In a spreadsheet, this is just a cell with the Person_ID. In a web app, it's a hyperlink.

**C) Vector Link (How)**
Jumps from one vector to the *next* vector in the chain, and to the *parallel* vector in an ancestor.

This is the most powerful one:

```
Next in life: S0 -> T1 -> S1 -> T2 -> S2
Parallel in ancestry: My T1 (age 6 move) <-> Father's T1 (age 6 move) <-> Grandfather's T1
```

You can encode it as:

```
next_element: FAM-0-IND001-S1
prev_element: FAM-0-IND001-S0
ancestral_parallel: FAM--1-IND101-T1
descendant_parallel: FAM-+1-IND301-T1
```

Now you can *track* a heading through time: Click your move at age 6, click "ancestral parallel," and you're looking at your father's move at age 6 on the map, with its own bearing.

### 4. The Cross-Reference Table

This is the master index that ties mapping to hierarchy. One row per element.

| Element_ID | Person | Gen | Type | Lat | Lon | Heading | Map_Link | Prev_ID | Next_ID | Ancestral_Parallel |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FAM-0-IND001-S0 | IND-001 | 0 | State | 44.12 | -107.45 | 180° | [OSM] | - | FAM-0-IND001-T1 | FAM--1-IND101-S0 |
| FAM-0-IND001-T1 | IND-001 | 0 | Transition | - | - | 167° | [Directions] | FAM-0-IND001-S0 | FAM-0-IND001-S1 | FAM--1-IND101-T1 |
| FAM-0-IND001-S1 | IND-001 | 0 | State | 41.12 | -104.56 | 352° | [OSM] | FAM-0-IND001-T1 | - | FAM--1-IND101-S1 |

If you have this table, you can generate the map automatically. If you have the map, you can reconstruct the table.

### 5. How to Actually Visualize the Hierarchy on a Map

Don't plot everyone on one flat map. Plot in layers by generation and by element type.

**Layering Strategy:**

1.  **Gen -2 States:** Small grey dots
2.  **Gen -1 States:** Medium blue dots
3.  **Gen 0 States:** Large red dots
4.  **Transitions:** Lines, color-coded by heading. North = blue, South = red, East = green, West = yellow. Thickness = speed.
5.  **Headings:** Short arrows emanating from each State point, showing $\mathbf{h}$ even when speed = 0. This shows *orientation* while dwelling.

When you turn on all layers, you see the ancestral network as a *flow field*. You can literally see the momentum: all the arrows in Gen -2 pointing NW, your arrow pointing SE — a reversal.

**Tracking View:** Click any arrow → popup shows:

```
IND-001, Age 6 Move
Bearing: 167°
Turn Angle from Previous: 175°
Ancestral Mean Bearing: 32°
Deviation: +135° from family
[View Father's Parallel Vector]
[View on Map]
```

### 6. Practical Workflow

**Step 1: Collect** — Use the 5-field minimum per person: Birth Lat/Lon, Reproduction Lat/Lon, Death Lat/Lon.

**Step 2: Encode** — Put them in CSV → Convert to GeoJSON (QGIS, geojson.io, or a simple script).

**Step 3: Link** — Add the three link fields to every feature: `map_link`, `next_element`, `ancestral_parallel`.

**Step 4: Track** — In QGIS or Google Earth, you can filter by `generation` to animate time. Play Gen -3 → -2 → -1 → 0 and watch the centroid move and the headings shift.

That animation *is* the identity. Not a static tree, but a moving field of points, headings, and transitions, all cross-referenced.

Want me to generate a complete working example — a small GeoJSON FeatureCollection with 3 generations, states + transitions + heading arrows + tracking links — that you could drop straight into geojson.io or QGIS and see?
