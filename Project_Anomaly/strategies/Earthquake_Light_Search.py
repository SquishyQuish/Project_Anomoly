# File: strategies/Earthquake_Light_Search.py

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from itertools import combinations

import google.generativeai as genai

# --- [Robust Pathing Configuration] ---
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)

# Build paths from the project root
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_eql.json")
PROMPT_FILE = os.path.join(PROJECT_ROOT, "prompts", "find_earthquake_lights.md")

# --- [Core Logic] ---


def load_api_key_from_config():
    """Loads API key from config file."""
    if not os.path.exists(CONFIG_FILE):
        print(f"[FATAL ERROR] Configuration file not found: '{CONFIG_FILE}'")
        return None
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f).get("api_key")
    except Exception as e:
        print(f"[FATAL ERROR] Could not read config file: {e}")
        return None


def configure_gemini(api_key):
    """Configures the Gemini API."""
    genai.configure(api_key=api_key)
    print("[SUCCESS] Gemini API configured successfully.")


def load_prompt_template():
    """Loads the specific prompt for this strategy."""
    try:
        with open(PROMPT_FILE, "r") as f:
            return f.read()
    except FileNotFoundError:
        print(f"[FATAL ERROR] Prompt file not found: {PROMPT_FILE}")
        return None


def query_gemini_json(prompt, retries=3, delay=5):
    """Sends a query expecting a JSON response."""
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        generation_config=genai.types.GenerationConfig(
            response_mime_type="application/json"
        ),
    )
    for attempt in range(retries):
        try:
            response = model.generate_content(prompt)
            return json.loads(response.text)
        except Exception as e:
            if attempt < retries - 1:
                print(f"[WARNING] API/JSON parse failed: {e}. Retrying in {delay}s...")
                time.sleep(delay)
            else:
                print(
                    f"[FAILURE] Could not get a valid JSON response for prompt: {prompt[:100]}..."
                )
    return None


def process_eql_events(eql_events):
    """Processes raw EQL data into the standard analysis format."""
    processed_results = []
    for event_data in eql_events:
        magnitude = event_data.get("magnitude", 0)

        # Scoring Logic: Higher magnitude implies a more significant geophysical event
        score = 5  # Base score for being a confirmed EQL event
        score += int(magnitude)  # Add the magnitude value directly to the score

        # Format into the standard event structure
        event = {
            "date": event_data.get("date"),
            "location": event_data.get("location", "Unknown Location"),
            "description": f"Earthquake Light (EQL) event: {event_data.get('description')}",
            "coincidence_score": score,
            "corroborating_evidence": [
                {
                    "type": "seismic_activity_signature",
                    "significance": "high",
                    "quantitative_signature": {"magnitude": magnitude},
                },
                {"type": "luminous_phenomenon", "significance": "high"},
            ],
        }
        processed_results.append(event)

    return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)


def save_results(results):
    """Saves the final results to the standard JSON file."""
    output_data = {
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_count": len(results),
        "strategy_used": "Earthquake_Light_Search",
        "events": results,
    }
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        print(f"[SUCCESS] Analysis results saved to '{OUTPUT_FILE}'")
    except Exception as e:
        print(f"[FAILURE] Could not write output file: {e}")


# --- [Main Execution Block] ---


def run():
    """Main function to execute the EQL search strategy."""
    print("--- [STRATEGY: EARTHQUAKE_LIGHT_SEARCH] ---")

    api_key = load_api_key_from_config()
    if not api_key:
        sys.exit(1)

    configure_gemini(api_key)

    prompt = load_prompt_template()
    if not prompt:
        sys.exit(1)

    print(" -> Searching for Earthquake Light (EQL) events...")
    response_data = query_gemini_json(prompt)

    if response_data and "eql_events" in response_data:
        event_list = response_data["eql_events"]
        print(f"[SUCCESS] Found {len(event_list)} EQL events.")

        processed_data = process_eql_events(event_list)
        save_results(processed_data)
    else:
        print("[FAILURE] Could not retrieve EQL events from model.")

    print("\n--- [STRATEGY COMPLETE] ---")


if __name__ == "__main__":
    run()
