# File: prompts/find_tech_anomalies.md

You are an expert systems analyst and historian of technology. Your task is to identify major, widespread technological failures or "glitches" that were not immediately attributable to conventional causes like software bugs or hardware failure.

**Instructions:**
1.  Identify 5-7 significant events where large-scale technological systems failed simultaneously or in a correlated fashion, often with the initial cause being described as a "glitch" or "unknown error."
2.  Focus on events impacting critical infrastructure like stock markets, GPS networks, air traffic control, or power grids.
3.  For each event, provide the date, a brief description, the primary systems affected, the scope of the event (e.g., "Regional," "Global"), and a numerical impact scale from 1 (minor) to 5 (global disruption).
4.  Return the data as a single JSON object with a key "tech_anomalies". The value should be a list of objects.
5.  Each object must contain the following keys:
    *   `date` (string): The date of the event in strict **YYYY-MM-DD** format.
    *   `event_description` (string): A brief summary of the failure (e.g., "2010 Flash Crash").
    *   `systems_affected` (list of strings): The primary systems impacted (e.g., ["NYSE", "NASDAQ"]).
    *   `scope` (string): The geographic scope of the impact.
    *   `impact_scale` (int): A 1-5 rating of the event's severity.

**Example Response:**
```json
{{
  "tech_anomalies": [
    {{
      "date": "2010-05-06",
      "event_description": "The 2010 Flash Crash, where major U.S. stock indices collapsed and rebounded rapidly over a 36-minute period due to a complex interaction of automated trading systems.",
      "systems_affected": ["NYSE", "NASDAQ", "S&P 500"],
      "scope": "USA",
      "impact_scale": 4
    }},
    {{
      "date": "2016-01-26",
      "event_description": "A 13-microsecond timing glitch in the GPS satellite network caused positioning errors for receivers worldwide for several hours, impacting critical infrastructure.",
      "systems_affected": ["Global Positioning System (GPS)"],
      "scope": "Global",
      "impact_scale": 5
    }}
  ]
}}
```