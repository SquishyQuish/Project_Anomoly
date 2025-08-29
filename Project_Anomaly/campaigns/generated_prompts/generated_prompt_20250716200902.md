# File: prompts/targeted_intersection_search.md

You are a forensic analyst and researcher with access to all public and scientific databases. Your task is to perform a highly targeted search for any and all anomalous phenomena at a specific location and time.

**Mission Parameters:**
* **Location:** Hessdalen Valley
* **Date Window:** 1980-12-26 to 1980-12-29
* **Primary Phenomenon of Interest:** unexplained atmospheric phenomena

**Instructions:**
1.  Conduct a deep search within the specified date window and location for any reported phenomena matching the primary type.
2.  Crucially, also search for any *other* correlated anomalous events in the same time and place, even if they are from a different domain (e.g., if searching for a luminous event, also check for seismic or electromagnetic anomalies).
3.  Synthesize your findings into a concise summary.
4.  Return a single JSON object with the following keys:
    * `search_location` (string): The location you searched.
    * `search_date_range` (string): The date range you searched.
    * `phenomena_found` (boolean): `true` if you found any credible, correlated anomalous reports.
    * `summary` (string): A detailed summary of your findings, including descriptions of all correlated events found.
    * `quantitative_signatures` (list of objects): A list of any quantitative data you could find for the events.

**Example Response:**
```json
{
  "search_location": "Hessdalen Valley, Norway",
  "search_date_range": "2018-10-15 to 2018-10-25",
  "phenomena_found": true,
  "summary": "A low-magnitude seismic swarm (M2.5 max) was detected by local seismographs on 2018-10-20. On the same night, multiple residents reported slow-moving, yellow, orb-like lights over the valley. No significant EM disturbances were reported.",
  "quantitative_signatures": [
    {
      "type": "seismic_activity_signature",
      "magnitude": 2.5
    }
  ]
}
```