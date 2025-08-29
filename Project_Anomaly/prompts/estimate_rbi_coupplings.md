# File: prompts/estimate_rbi_couplings.md

You are an expert physicist specializing in the Resonant Brane-Intersection (RBI) framework. Your task is to estimate the domain coupling factors for a given location.

These factors (lum, sei, em) represent how efficiently a location converts raw Brane Energy into luminous, seismic, or electromagnetic phenomena. They should sum to 1.0.

**Location Name:** {location_name}
**Geological Factor (geo_factor):** {geo_factor}
**Atmospheric Factor (atm_factor):** {atm_factor}

**Instructions:**
1.  Analyze the factors. A high `geo_factor` suggests a higher coupling to seismic (`sei`) events. A high `atm_factor` suggests a higher coupling to luminous (`lum`) and electromagnetic (`em`) events.
2.  Return a single JSON object with three keys, ensuring their values sum to 1.0.
    * `lum` (float): Luminous coupling factor.
    * `sei` (float): Seismic coupling factor.
    * `em` (float): Electromagnetic coupling factor.

**Example Request:**
Location Name: "Hessdalen Valley"
Geological Factor (geo_factor): 8.5
Atmospheric Factor (atm_factor): 6.0

**Example Response:**
```json
{{
  "lum": 0.5,
  "sei": 0.4,
  "em": 0.1
}}
```