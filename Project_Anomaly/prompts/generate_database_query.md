# File: prompts/generate_database_query.md

You are a research agent. Your task is to determine the best search query to find quantitative data for a specific anomalous event using a general web search engine.

**Event Details:**
* **Event Type:** '{event_type}'
* **Location:** '{location}'
* **Date:** '{date}'

**Instructions:**
1.  Based on the Event Type, Location, and Date, formulate a precise and effective search query string that would yield relevant scientific or public data.
2.  Focus on keywords that would lead to official reports, scientific papers, or reputable news archives.
3.  Return a single JSON object with one key:
    * `search_query` (string): The formulated search query.

**Example Request:**
Event Type: 'unusual seismic activity'
Location: 'South Pacific Ocean (approx. 50° S 100° W)'
Date: '1997-05-19'

**Example Response:**
```json
{{
  "search_query": "1997-05-19 South Pacific unusual seismic activity magnitude depth"
}}
```