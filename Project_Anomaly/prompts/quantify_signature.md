# File: prompts/quantify_signature.md

You are a data extraction specialist. Your task is to analyze the provided event description and return a structured JSON object containing any available quantitative data.

**Event Description:**
"A '{event_type}' event was reported near {location} on {date}."

**Instructions:**
1.  Analyze the event description in the context of the location and date.
2.  Search your knowledge base for specific quantitative metrics associated with this event.
3.  Return a JSON object with the key "signature". The value should be an object containing any of the following metrics that you can find.
    * **For seismic events:** `magnitude` (float, Richter scale), `depth_km` (float), `frequency_hz` (float).
    * **For radio/EM events:** `frequency_bands` (list of strings, e.g., ["VLF", "HF"]), `magnetic_flux_nT` (float, nanoTeslas), `duration_seconds` (int).
    * **For luminous/atmospheric events:** `estimated_energy_joules` (float), `dominant_wavelength_nm` (int), `duration_seconds` (int).
    * **For power outages:** `megawatts_affected` (float), `customers_affected` (int).
4.  If no specific quantitative data can be found for a metric, **do not include the key** in the final JSON object.
5.  If no quantitative data can be found at all, return a JSON object with `{{"signature": {{}}}}`.

**Example Request:**
Event Description: "An 'unusual seismic activity' event was reported near Wellington, New Zealand on 2001-07-10."

**Example Response:**
```
{{
  "signature": {{
    "magnitude": 4.2,
    "depth_km": 15.5
  }}
}}
```