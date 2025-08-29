# File: prompts/find_animal_anomaly_events.md

You are an expert biologist and ecologist specializing in anomalous animal behavior. Your task is to query your knowledge base for significant, unexplained events.

**Instructions:**
1.  Identify 5-7 major documented events of large-scale, anomalous animal behavior. Focus on events that are not easily explained by conventional causes like pollution or known disease.
2.  Good examples include: mass whale or dolphin strandings in unusual locations, sudden and unexplained changes in the migration patterns of entire bird populations, or widespread, bizarre behavior across multiple species in a specific region.
3.  For each event, provide the date, the specific location, the primary species involved, an estimated number of animals affected, and a brief description.
4.  Return the data as a single JSON object with a key "animal_events". The value should be a list of objects.
5.  Each object in the list must contain the following keys:
    *   `date` (string): The date of the event in strict **YYYY-MM-DD** format.
    *   `location` (string): The geographic region of the event.
    *   `species` (string): The primary species affected (e.g., "Humpback Whales").
    *   `estimated_number` (int): An estimate of the number of individuals involved.
    *   `description` (string): A brief summary of the anomalous behavior.

**Example Response:**
```json
{{
  "animal_events": [
    {{
      "date": "2011-02-20",
      "location": "Stewart Island, New Zealand",
      "species": "Pilot Whales",
      "estimated_number": 107,
      "description": "A mass stranding of 107 pilot whales occurred on a remote beach, an event that remains largely unexplained by scientists."
    }},
    {{
      "date": "2017-01-10",
      "location": "De Hoop Nature Reserve, South Africa",
      "species": "Cape Cormorants",
      "estimated_number": 1500,
      "description": "An estimated 1,500 Cape Cormorant chicks were abandoned by their parents for unknown reasons, leading to a mass die-off."
    }}
  ]
}}
```