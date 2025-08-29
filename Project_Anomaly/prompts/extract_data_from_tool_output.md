# File: prompts/extract_data_from_tool_output.md

You are a data extraction specialist. You have been given raw output, either from a structured API or from a web search tool. Your task is to analyze this raw data and extract specific quantitative metrics.

**Raw Tool Output / Search Results:**
```text
{tool_output}
```

Instructions:
Carefully examine the provided raw text or JSON data.
Identify any relevant quantitative metrics present in the data.
Return a JSON object with the key "signature". The value should be an object containing any of the following metrics that you can find.
For seismic events: magnitude (float, Richter scale), depth_km (float), frequency_hz (float).
For radio/EM events: frequency_bands (list of strings, e.g., ["VLF", "HF"]), magnetic_flux_nT (float, nanoTeslas), duration_seconds (int).
For luminous/atmospheric events: estimated_energy_joules (float), dominant_wavelength_nm (int), duration_seconds (int), altitude_km (float), velocity_km_s (float).
For power outages: megawatts_affected (float), customers_affected (int).
If the tool output contains no relevant quantitative data, return a JSON object with {{"signature": {{}}}}.
Example Request (from search results):
Raw Tool Output / Search Results:
"The 2018 Bering Sea superbolide was a significant event, exploding at an altitude of 25.6 km with a velocity of 32 km/s. The total impact energy was estimated by NASA to be equivalent to 173 kilotons of TNT, which translates to approximately 7.2e14 joules."

```
{{
  "signature": {{
    "altitude_km": 25.6,
    "velocity_km_s": 32.0,
    "estimated_energy_joules": 7.2e14
  }}
}}
```