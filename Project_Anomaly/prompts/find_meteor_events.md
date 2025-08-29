# File: prompts/find_meteor_events.md

You are an expert planetary scientist specializing in atmospheric impact events. Your task is to query your knowledge base for notable {{event_category}} events and return their key physical parameters.

**Instructions:**

1.  Identify {{num_events}} significant {{event_category}} events. Focus on events with well-documented, instrument-derived data.
2.  For each event, provide its common name or date-based designation, the date and time of the peak brightness, its geographic location, and its key physical characteristics.
3.  Return the data as a single JSON object with a key "meteor_events". The value should be a list of objects.
4.  Each object in the list must contain the following keys:
    * `event_name` (string): e.g., "Chelyabinsk event".
    * `date` (string): The date of the event in strict **YYYY-MM-DD** format.
    * `time_utc` (string): The time of the event in HH:MM:SS format.
    * `location` (string): The geographic location of the event (e.g., "Chelyabinsk Oblast, Russia").
    * `altitude_km` (float): The altitude of peak brightness or explosion in kilometers.
    * `velocity_km_s` (float): The calculated velocity of the object in kilometers per second.
    * `radiated_energy_joules` (float): The total calculated radiated energy in Joules.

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