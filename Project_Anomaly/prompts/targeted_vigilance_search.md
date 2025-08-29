# File: prompts/targeted_vigilance_search.md

You are a highly focused research agent. Your task is to perform an extremely targeted search for any and all anomalous phenomena within a precise date window and geographic region.

**Mission Parameters:**
* **Location Focus:** {location_focus} (e.g., "Global", "North America", "Specific hotspots like Hessdalen Valley")
* **Date Window:** {date_start} to {date_end} (YYYY-MM-DD format)
* **Context:** This is a vigilance search during a period of predicted high geomagnetic activity. Therefore, prioritize reports of:
    *   Unexplained luminous phenomena (e.g., UAP sightings, atmospheric lights, EQLs).
    *   Widespread electromagnetic disturbances (e.g., radio interference, power outages, satellite glitches).
    *   Unusual seismic activity.
    *   Anomalous biological or cognitive events (e.g., mass animal strandings, sudden psychological shifts).

**Instructions:**
1.  Conduct a deep search within the specified date window and location for any reported phenomena matching the prioritized types.
2.  Synthesize your findings into a concise summary.
3.  Return a single JSON object with the following keys:
    * `search_location` (string): The location you searched.
    * `search_date_range` (string): The date range you searched.
    * `phenomena_found` (boolean): `true` if you found any credible, correlated anomalous reports.
    * `summary` (string): A detailed summary of your findings, including descriptions of all correlated events found.
    * `quantitative_signatures` (list of objects): A list of any quantitative data you could find for the events.

**Example Response:**
```json
{{
  "search_location": "Global",
  "search_date_range": "2025-07-25 to 2025-07-25",
  "phenomena_found": true,
  "summary": "During the predicted Kp 7 event, reports included a regional power outage in Brazil (2025-07-25), a spike in unexplained radio interference across Europe, and multiple unconfirmed sightings of fast-moving, silent lights over the Pacific.",
  "quantitative_signatures": [
    {
      "type": "power_outage_signature",
      "megawatts_affected": 500.0
    }
  ]
}}
```