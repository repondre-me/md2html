# GTFS Realtime: Real-Time Transit Data Specification

## What Is GTFS Realtime?

**GTFS Realtime** is an extension to GTFS Schedule that allows transit agencies to provide **live, up-to-date information** about their fleet to application developers. While GTFS Schedule describes what is *planned* to happen, GTFS Realtime describes what is *actually* happening.

It was designed with three goals in mind: ease of implementation, good interoperability with GTFS Schedule, and a focus on passenger information.

> **Data format**: GTFS Realtime uses **Protocol Buffers** (protobuf), a language-neutral, platform-neutral mechanism for serializing structured data. Feeds are served via HTTP as binary `.pb` files.
>
> **Current version**: v2.0. The `.proto` definition file is maintained at [gtfs.org](https://gtfs.org/documentation/realtime/proto/).

### What GTFS Realtime Does

- **Trip Updates**: delays, cancellations, route changes, skipped stops
- **Vehicle Positions**: real-time vehicle location, speed, congestion level
- **Service Alerts**: station closures, line disruptions, planned events

### Common Use Cases

| Use Case | Examples |
|----------|----------|
| **Live Departure Boards** | "Next bus in 3 minutes" at a stop |
| **Real-Time Trip Planning** | Apps adjusting routes based on delays |
| **Vehicle Tracking** | "Where is my bus?" maps |
| **Service Alerts** | Push notifications about disruptions |
| **Performance Analytics** | On-time performance measurement |

---

## Protocol Buffers Overview

GTFS Realtime uses **Protocol Buffers** (protobuf) as its data serialisation format. Protobuf is:

- **Compact**: binary encoding produces smaller payloads than XML or JSON
- **Fast**: serialisation/deserialisation is more efficient
- **Structured**: data schema is defined in a `.proto` file
- **Multi-language**: generated code for Java, C++, Python, Go, JavaScript, Ruby, and more

The schema is defined in [`gtfs-realtime.proto`](https://github.com/google/transit/blob/master/gtfs-realtime/proto/gtfs-realtime.proto), which consumers use to generate language-specific code for parsing feeds.

> **Key concept**: Even though protobuf data is binary, the specification defines the exact structure. Tools can convert protobuf to human-readable formats like JSON for debugging.

---

## Feed Structure

Every GTFS Realtime feed follows the same top-level structure:

```
FeedMessage
├── FeedHeader (required)
│   ├── gtfs_realtime_version (string)
│   ├── incrementality (enum: FULL_DATASET, DIFFERENTIAL)
│   └── timestamp (uint64)
└── FeedEntity[] (required)
    ├── id (string)
    └── (one of the following)
        ├── trip_update (TripUpdate)
        ├── vehicle (VehiclePosition)
        └── alert (Alert)
```

### FeedMessage

The root message. Contains header metadata and repeated entity entries.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `header` | FeedHeader | **Required** | Feed metadata |
| `entity` | FeedEntity[] | **Required** | At least one entity must be present if there is real-time data |

### FeedHeader

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `gtfs_realtime_version` | string | **Required** | Must be `"2.0"` for v2.0 feeds |
| `incrementality` | enum | Optional | `FULL_DATASET` (0, default) or `DIFFERENTIAL` (1) |
| `timestamp` | uint64 | **Required** | POSIX timestamp of when the feed was generated |

---

## Feed Entities

### 1. Trip Updates (`trip_update`)

Describes **real-time progress** along a scheduled trip — delays, cancellations, route modifications.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `trip` | TripDescriptor | **Required** | Identifies the trip |
| `vehicle` | VehicleDescriptor | Optional | Vehicle operating the trip |
| `stop_time_update[]` | StopTimeUpdate | Optional | Per-stop arrival/departure updates |
| `timestamp` | uint64 | Optional | When the update was generated |
| `delay` | int32 | Optional | Overall delay (seconds, negative = ahead of schedule) |
| `trip_properties` | TripProperties | Optional | Modified trip properties (route_id, shape_id, etc.) |

**StopTimeUpdate fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `stop_sequence` | uint32 | Conditionally | Stop order in `stop_times.txt` |
| `stop_id` | string | Conditionally | Stop identifier from `stops.txt` |
| `arrival` | StopTimeEvent | Optional | Updated arrival time |
| `departure` | StopTimeEvent | Optional | Updated departure time |
| `schedule_relationship` | enum | Optional | `SCHEDULED` (0), `SKIPPED` (1), `NO_DATA` (2) |

**StopTimeEvent** contains `delay` (seconds), `time` (POSIX timestamp), or `uncertainty` (seconds).

**TripDescriptor fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `trip_id` | string | Conditionally | From `trips.txt` |
| `route_id` | string | Optional | From `routes.txt` |
| `direction_id` | uint32 | Optional | From `trips.txt` |
| `start_time` | string | Optional | Scheduled start time in `HH:MM:SS` |
| `start_date` | string | Optional | Service date in `YYYYMMDD` |
| `schedule_relationship` | enum | Optional | `SCHEDULED` (0), `ADDED` (1), `CANCELED` (2), `DUPLICATED` (3) |

**Example (JSON representation for readability):**

```json
{
  "entity": [{
    "id": "1",
    "trip_update": {
      "trip": {
        "trip_id": "T101",
        "start_time": "14:00:00",
        "start_date": "20260622"
      },
      "stop_time_update": [{
        "stop_sequence": 5,
        "arrival": { "delay": 120 },
        "departure": { "delay": 120 }
      }]
    }
  }]
}
```

### 2. Vehicle Positions (`vehicle`)

Describes the **current location and status** of a vehicle.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `trip` | TripDescriptor | Optional | Trip the vehicle is operating |
| `vehicle` | VehicleDescriptor | Optional | Vehicle identification |
| `position` | Position | Optional | Geographic position |
| `current_stop_sequence` | uint32 | Optional | Current stop index in the trip |
| `stop_id` | string | Optional | Current stop identifier |
| `current_status` | enum | Optional | `INCOMING_AT` (0), `STOPPED_AT` (1), `IN_TRANSIT_TO` (2) |
| `timestamp` | uint64 | Optional | POSIX timestamp of the position reading |
| `congestion_level` | enum | Optional | `UNKNOWN_CONGESTION_LEVEL` (0), `RUNNING_SMOOTHLY` (1), `STOP_AND_GO` (2), `CONGESTION` (3), `SEVERE_CONGESTION` (4) |
| `occupancy_status` | enum | Optional | `EMPTY` (0), `MANY_SEATS_AVAILABLE` (1), `FEW_SEATS_AVAILABLE` (2), `STANDING_ROOM_ONLY` (3), `CRUSHED_STANDING_ROOM_ONLY` (4), `FULL` (5), `NOT_ACCEPTING_PASSENGERS` (6) |

**Position fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `latitude` | float | **Required** | WGS 84 latitude |
| `longitude` | float | **Required** | WGS 84 longitude |
| `bearing` | float | Optional | Direction of travel in degrees (0–360) |
| `odometer` | double | Optional | Distance traveled |
| `speed` | float | Optional | Speed in m/s |

**Example:**

```json
{
  "entity": [{
    "id": "v42",
    "vehicle": {
      "trip": { "trip_id": "T101" },
      "vehicle": { "id": "BUS-221", "license_plate": "ABC-1234" },
      "position": {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "bearing": 180.0,
        "speed": 8.5
      },
      "current_stop_sequence": 3,
      "current_status": "IN_TRANSIT_TO",
      "timestamp": 1719072000,
      "occupancy_status": "FEW_SEATS_AVAILABLE"
    }
  }]
}
```

### 3. Service Alerts (`alert`)

Provides **notifications** about events affecting the transit network.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `active_period[]` | TimeRange | Optional | Periods when the alert is active |
| `informed_entity[]` | EntitySelector | **Required** | Entities affected by the alert |
| `cause` | enum | Optional | `UNKNOWN_CAUSE` (1), `OTHER_CAUSE` (2), `TECHNICAL_PROBLEM` (3), `STRIKE` (4), `DEMONSTRATION` (5), `ACCIDENT` (6), `HOLIDAY` (7), `WEATHER` (8), `MAINTENANCE` (9), `CONSTRUCTION` (10), `POLICE_ACTIVITY` (11), `MEDICAL_EMERGENCY` (12) |
| `effect` | enum | **Required** | `NO_SERVICE` (1), `REDUCED_SERVICE` (2), `SIGNIFICANT_DELAYS` (3), `DETOUR` (4), `ADDITIONAL_SERVICE` (5), `MODIFIED_SERVICE` (6), `OTHER_EFFECT` (7), `UNKNOWN_EFFECT` (8), `STOP_MOVED` (9), `NO_EFFECT` (10), `ACCESSIBILITY_ISSUE` (11) |
| `url` | TranslatedString | Optional | URL with more information |
| `header_text` | TranslatedString | **Required** | Alert headline |
| `description_text` | TranslatedString | **Required** | Full alert description |
| `tts_header_text` | TranslatedString | Optional | Text-to-speech version of the header |
| `tts_description_text` | TranslatedString | Optional | Text-to-speech version of the description |
| `severity_level` | enum | Optional | `UNKNOWN_SEVERITY` (1), `INFO` (2), `WARNING` (3), `SEVERE` (4) |

**EntitySelector** identifies which agency, route, trip, or stop is affected.

**Example:**

```json
{
  "entity": [{
    "id": "alert-99",
    "alert": {
      "active_period": [
        { "start": 1719072000, "end": 1719158400 }
      ],
      "informed_entity": [
        { "route_id": "M15" }
      ],
      "cause": "CONSTRUCTION",
      "effect": "DETOUR",
      "header_text": {
        "translation": [
          { "text": "M15 Bus Detour", "language": "en" }
        ]
      },
      "description_text": {
        "translation": [
          { "text": "M15 buses are detoured due to construction at 42nd St.", "language": "en" }
        ]
      },
      "severity_level": "WARNING"
    }
  }]
}
```

---

## Publishing Best Practices

- **Update frequency**: Refresh the feed as often as new data is available (ideally every 10–30 seconds for vehicle positions)
- **Feed availability**: The feed URL should be stable and publicly accessible
- **Scheduling**: For Trip Updates, provide predictions for all stops along the trip, not just the next stop
- **Timestamps**: Use POSIX (epoch) seconds for all timestamp fields
- **Incrementality**: Start with `FULL_DATASET` — `DIFFERENTIAL` is advanced and requires careful consumer-side merging
- **Matching**: Use consistent `trip_id` values between GTFS Schedule and GTFS Realtime to ensure proper matching
- **No data**: If a trip has no real-time data, omit it from the feed rather than sending "on time" predictions
- **Service Alerts**: Include clear, actionable information — riders need to know what is happening, where, and for how long
- **Cancellations**: Use `schedule_relationship: CANCELED` in Trip Updates rather than (or in addition to) Service Alerts
- **Validate**: Test your feed using the official GTFS Realtime validator and the [GTFS Realtime Autodoc](https://laidig.github.io/gtfs-rt-autodoc/)

---

## References

- **GTFS Realtime Reference (Canonical):** [https://gtfs.org/documentation/realtime/reference/](https://gtfs.org/documentation/realtime/reference/)
- **GTFS Realtime Protobuf Definition:** [https://gtfs.org/documentation/realtime/proto/](https://gtfs.org/documentation/realtime/proto/)
- **GTFS Realtime Best Practices:** [https://gtfs.org/documentation/realtime/realtime-best-practices/](https://gtfs.org/documentation/realtime/realtime-best-practices/)
- **Google's GTFS Realtime Overview:** [https://developers.google.com/transit/gtfs-realtime](https://developers.google.com/transit/gtfs-realtime)
- **Protocol Buffers (Official Docs):** [https://developers.google.com/protocol-buffers](https://developers.google.com/protocol-buffers)
- **GTFS GitHub Repository (google/transit):** [https://github.com/google/transit](https://github.com/google/transit)
- **MobilityData (GTFS Steward):** [https://mobilitydata.org/](https://mobilitydata.org/)
- **GTFS.org (Home of the Standard):** [https://gtfs.org/](https://gtfs.org/)
- **GTFS Realtime Autodoc:** [https://laidig.github.io/gtfs-rt-autodoc/](https://laidig.github.io/gtfs-rt-autodoc/)
- **Official Language Bindings:** [https://github.com/google/gtfs-realtime-bindings](https://github.com/google/gtfs-realtime-bindings)
