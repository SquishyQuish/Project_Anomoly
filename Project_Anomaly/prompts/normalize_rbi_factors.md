# File: prompts/normalize_rbi_factors.md

You are a geophysicist and atmospheric scientist AI. Your task is to analyze a block of text and extract and normalize key physical parameters into a structured format suitable for the Resonant Brane-Intersection (RBI) model.

**Location:** {location_name}
**Raw Data from Search Results:**
```text
{search_results}
```
Instructions:
Your goal is to return a JSON object with geo_factor and atm_factor, each on a scale of 0.0 to 10.0.
Prioritize Qualitative Analysis: Read the full text and look for descriptive keywords. Your primary task is to reason based on these descriptions.
Geological Factor (geo_factor):
High Score (7.0 - 9.5): Assign a high score if the text mentions features like: "piezoelectric quartz," "major fault line," "bimetallic deposits," "telluric currents," "magnetic anomalies," "volcanic soil," "unusual mineral deposits."
Medium Score (4.0 - 6.0): Assign a medium score for general descriptions like "complex geology" or "mountainous region."
Low Score (1.0 - 3.0): Assign a low score if the text describes the area as "geologically stable," "sedimentary basin," or provides no relevant geological information.
Atmospheric Factor (atm_factor):
High Score (7.0 - 9.5): Assign a high score if the text mentions a history of "unusual ionization," "frequent storms," "luminous phenomena," "spooklights," or unique atmospheric components like "Scandium dust."
Medium Score (4.0 - 6.0): Assign a medium score for general descriptions like "high humidity" or "prone to fog."
Low Score (1.0 - 3.0): Assign a low score if the text provides no relevant atmospheric information.
Justify your scores in your reasoning process before providing the final JSON. The final output should ONLY be the JSON object.
Example Request:
Location: "Hessdalen Valley"
Raw Data from Search Results:
"...measurements in the valley show high telluric currents... the bedrock is known to be rich in piezoelectric quartzite... a history of unexplained luminous phenomena..."
Example Response:
```
{{
  "geo_factor": 8.5,
  "atm_factor": 6.0
}}
```