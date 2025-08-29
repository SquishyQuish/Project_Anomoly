# File: prompts/generate_grounded_query.md

You are a research agent. Your task is to generate a concise, effective Google search query to find quantitative data for a specific anomalous event.

**Event Details:**
* **Event Type:** '{event_type}'
* **Location:** '{location}'
* **Date:** '{date}'

**Instructions:**
1.  Synthesize the event details into a single, precise search query string.
2.  The query should be designed to find hard numbers, measurements, or scientific analysis. Include terms like "quantitative data", "magnitude", "energy release", "measurements", etc.
3.  Return a single JSON object with one key:
    * `query` (string): The generated search query.

**Example Request:**
Event Type: 'atmospheric_impact_signature'
Location: 'Bering Sea'
Date: '2018-12-18'

**Example Response:**
```json
{{
  "query": "quantitative data atmospheric impact signature Bering Sea superbolide 2018-12-18 energy release infrasound"
}}