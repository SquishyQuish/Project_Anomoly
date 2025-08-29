# File: prompts/find_frb_events.md

You are an expert radio astronomer and data archivist. Your task is to query your knowledge base for notable {{event_category}} events and return their key properties.

**Instructions:**

1.  Identify {{num_events}} significant {{event_category}} events. Include both repeating and non-repeating examples if possible.
2.  For each event, provide its common name/designation, the date of discovery, its sky coordinates, and its measured Dispersion Measure (DM) in units of pc/cm³.
3.  Return the data as a single JSON object with a key "frb_events". The value should be a list of objects.
4.  Each object in the list must contain the following keys:
    * `event_name` (string): e.g., "FRB 200428" or "The Lorimer Burst".
    * `date` (string): The date of discovery in strict **YYYY-MM-DD** format.
    * `sky_coordinates` (string): The location of the event, typically RA and Dec.
    * `dispersion_measure_pc_cm3` (float): The measured Dispersion Measure.

**Example Response:**

```json
{{
  "{{meteor_events}}": [
    {{
      "{{event_name}}": "{{Chelyabinsk event}}",
      "{{date}}": "{{2013-02-15}}",
      "{{time_utc}}": "{{03:20:26}}",
      "{{location}}": "{{Chelyabinsk Oblast, Russia}}",
      "{{altitude_km}}": 29.7,
      "{{velocity_km_s}}": 19.16,
      "{{radiated_energy_joules}}": 2.0e14
    }},
    {{
      "{{event_name}}": "{{Kamchatka superbolide}}",
      "{{date}}": "{{2018-12-18}}",
      "{{time_utc}}": "{{23:48:20}}",
      "{{location}}": "{{Bering Sea}}",
      "{{altitude_km}}": 25.6,
      "{{velocity_km_s}}": 32.0,
      "{{radiated_energy_joules}}": 7.1e14
    }}
  ]
}}
```