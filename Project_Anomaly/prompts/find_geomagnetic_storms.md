# File: prompts/find_geomagnetic_storms.md

You are an expert space weather physicist with access to NOAA and global observatory records. Your task is to identify historical, major geomagnetic storm events.

**Instructions:**
1.  Identify 5-7 of the most powerful geomagnetic storms recorded since 1980. Focus on events classified as "Severe" (G4) or "Extreme" (G5) on the NOAA G-scale, or those with a Kp-index of 8 or higher.
2.  For each event, provide its common name (if any), the peak date, its maximum Kp-index, and its G-scale classification.
3.  Return the data as a single JSON object with a key "geomagnetic_storms". The value should be a list of objects.
4.  Each object in the list must contain the following keys:
    *   `date` (string): The date of the storm's peak in strict **YYYY-MM-DD** format.
    *   `event_name` (string): The common name of the storm (e.g., "The Bastille Day Event," "The 2003 Halloween Storms").
    *   `kp_index` (int): The maximum Kp-index reached during the storm (0-9).
    *   `g_scale` (string): The NOAA Space Weather Scale classification (e.g., "G4", "G5").

**Example Response:**
```json
{{
  "geomagnetic_storms": [
    {{
      "date": "1989-03-13",
      "event_name": "The Great Geomagnetic Storm of March 1989",
      "kp_index": 9,
      "g_scale": "G5"
    }},
    {{
      "date": "2003-10-29",
      "event_name": "The 2003 Halloween Storms",
      "kp_index": 9,
      "g_scale": "G5"
    }}
  ]
}}
```