# File: Test/strategies/meteorite_impact_search.py (Refactored)

# --- [Universal Path & Import Setup] ---
import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from itertools import combinations

# The clean "FRB Method" to find the project root ('Test' directory)
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)

# The ONE LINE that solves the import error
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Now that Python knows where to look, the import works directly
from chimera_core import ChimeraModels, ChimeraPrompts

# --- [End of Setup] ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(
    PROJECT_ROOT, "analysis_results_meteorite.json"
)  # Use a unique name
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def process_meteor_events(meteor_events: list) -> list:
    """Processes raw meteor data into the standard analysis format."""
    processed_results = []
    for event_data in meteor_events:
        energy = event_data.get("radiated_energy_joules", 0)

        # Scoring Logic
        score = 5
        if energy > 1.0e14:
            score += 3
        if energy > 5.0e14:
            score += 2

        event = {
            "date": event_data.get("date"),
            "location": event_data.get("location", "Unknown Location"),
            "description": f"Meteor superbolide event: {event_data.get('event_name')}.",
            "coincidence_score": score,
            "corroborating_evidence": [
                {
                    "type": "atmospheric_impact_signature",
                    "significance": "high",
                    "quantitative_signature": {
                        "altitude_km": event_data.get("altitude_km"),
                        "velocity_km_s": event_data.get("velocity_km_s"),
                        "radiated_energy_joules": energy,
                    },
                }
            ],
        }
        processed_results.append(event)

    return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)


def save_results(results: list):
    """Saves the final results to the standard JSON file."""
    output_data = {
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_count": len(results),
        "strategy_used": "Meteorite_Impact_Search",
        "events": results,
    }
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Meteorite analysis results saved to '{OUTPUT_FILE}'")
    except Exception as e:
        logger.error(f"Could not write output file: {e}")


def run(models: ChimeraModels, prompts: ChimeraPrompts):
    """Main function to execute the meteor search strategy."""
    print("\n--- [STRATEGY: METEORITE_IMPACT_SEARCH] ---")

    prompt_template = prompts.get("find_meteor_events.md")
    if not prompt_template:
        logger.error("Could not load prompt template for meteor search.")
        return

    prompt = prompt_template.format(
        event_category="meteor superbolide", num_events="5-7"
    )

    print(" -> Searching for meteor superbolide events from catalog...")
    response_data = models.query_json_flash(prompt)

    if response_data and "meteor_events" in response_data:
        event_list = response_data["meteor_events"]
        logger.info(f"Found {len(event_list)} meteor events.")
        processed_data = process_meteor_events(event_list)
        save_results(processed_data)
    else:
        logger.warning("Could not retrieve meteor events from model.")


if __name__ == "__main__":
    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
        chimera_prompts = ChimeraPrompts(
            prompt_dir=os.path.join(PROJECT_ROOT, "prompts")
        )
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)

    run(chimera_models, chimera_prompts)
