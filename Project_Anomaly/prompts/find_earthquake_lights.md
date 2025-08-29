# File: prompts/find_earthquake_lights.md

You are an expert seismologist and research historian. Your task is to query your knowledge base for credible "Earthquake Light" (EQL) events.

**Instructions:**

1.  Identify 5-7 events where significant seismic activity (magnitude 4.0 or greater) was concurrent with documented, unexplained luminous phenomena in the immediate vicinity.
2.  For each event, provide the date, location, a brief description of the sighting, and the magnitude of the associated earthquake.
3.  Return the data as a single JSON object with a key "eql_events". The value should be a list of objects.
4.  Each object in the list must contain the following keys:
    * `date` (string): The date of the earthquake in strict **YYYY-MM-DD** format.
    * `location` (string): The geographic region of the event.
    * `description` (string): A brief summary of the luminous sighting.
    * `magnitude` (float): The Richter scale magnitude of the earthquake.

**Example Response:**

```json
{{
  "eql_events": [
    {{
      "date": "2017-09-08",
      "location": "Oaxaca, Mexico",
      "description": "Bright blue and green flashes, described as 'disco lights in the sky,' were widely reported and filmed during the powerful M8.2 Chiapas earthquake.",
      "magnitude": 8.2
    }},
    {{
      "date": "2009-04-06",
      "location": "L'Aquila, Italy",
      "description": "Flames of light, described as being like 'strobe lights,' were observed flickering from the pavement of a historical street hours before the M6.3 earthquake.",
      "magnitude": 6.3
    }}
  ]
}}
```