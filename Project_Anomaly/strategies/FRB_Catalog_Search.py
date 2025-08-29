# File: Test/strategies/FRB_Catalog_Search.py (Refactored)

import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from itertools import combinations

# Universal Path & Import Setup
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from chimera_core import ChimeraModels, ChimeraPrompts

# Configuration
OUTPUT_FILE = os.path.join(
    PROJECT_ROOT, "analysis_results_frb.json"
)  # Give it a unique name
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def process_frb_events(frb_events: list) -> list:
    # ... (This function's logic is fine) ...
    processed_results = []
    for frb in frb_events:
        dm = frb.get("dispersion_measure_pc_cm3", 0)
        score = 5
        if dm > 500:
            score += 3
        if dm > 1000:
            score += 2
        event = {
            "date": frb.get("date"),
            "location": frb.get("sky_coordinates", "Unknown"),
            "description": f"Fast Radio Burst event: {frb.get('event_name')}.",
            "coincidence_score": score,
            "corroborating_evidence": [
                {
                    "type": "fast_radio_burst_signature",
                    "significance": "high",
                    "quantitative_signature": {"dispersion_measure_pc_cm3": dm},
                }
            ],
        }
        processed_results.append(event)
    return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)


def save_results(results: list):
    # ... (This function's logic is fine) ...
    output_data = {
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_count": len(results),
        "strategy_used": "FRB_Catalog_Search",
        "events": results,
    }
    with open(OUTPUT_FILE, "w") as f:
        json.dump(output_data, f, indent=4)
    logger.info(f"FRB analysis results saved to '{OUTPUT_FILE}'")


def run(models: ChimeraModels, prompts: ChimeraPrompts):
    print("\n--- [STRATEGY: FRB_CATALOG_SEARCH] ---")
    prompt_template = prompts.get("find_frb_events.md")
    if not prompt_template:
        return
    prompt = prompt_template.format(
        event_category="Fast Radio Burst (FRB)", num_events="5-7"
    )
    response_data = models.query_json_flash(prompt)
    if response_data and "frb_events" in response_data:
        processed_data = process_frb_events(response_data["frb_events"])
        save_results(processed_data)
    else:
        logger.warning("Could not retrieve FRB events.")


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
