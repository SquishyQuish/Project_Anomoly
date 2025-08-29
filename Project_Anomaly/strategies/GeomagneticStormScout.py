# File: strategies/GeomagneticStormScout.py

import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
from itertools import combinations

# --- [Universal Path & Import Setup] ---
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from chimera_core import ChimeraModels, ChimeraPrompts
# --- [End of Setup] ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_geomagnetic_storms.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class GeomagneticStormScout:
    def __init__(self, models: ChimeraModels, prompts: ChimeraPrompts):
        self.models = models
        self.prompts = prompts

    def find_major_storms(self) -> list:
        """Finds documented cases of major geomagnetic storms (G4/G5 or high Kp)."""
        print("\n--- [GEOMAGNETIC STORM SCOUT - PHASE 1: FINDING STORMS] ---")
        prompt_template = self.prompts.get("find_geomagnetic_storms.md")
        if not prompt_template:
            logger.error("Could not load 'find_geomagnetic_storms.md' prompt.")
            return []
            
        print(" -> Searching for major geomagnetic storm events...")
        response = self.models.query_json_flash(prompt_template)
        if response and "geomagnetic_storms" in response:
            events = response["geomagnetic_storms"]
            logger.info(f"Identified {len(events)} major geomagnetic storm events.")
            return events
        logger.warning("Could not identify any major geomagnetic storm events.")
        return []

    def process_events(self, events: list) -> list:
        """Processes raw storm data into the standard analysis format."""
        processed_results = []
        for event_data in events:
            # Scoring logic based on the Kp-index
            kp_index = event_data.get("kp_index", 0)
            score = 5 + (kp_index * 1.5) # A Kp 9 storm gets a score of 18.5
            
            event = {
                "date": event_data.get("date"),
                "location": "Global", # These events are planetary in scale
                "description": f"Major Geomagnetic Storm: {event_data.get('event_name')}",
                "coincidence_score": score,
                "corroborating_evidence": [{
                    "type": "anomalous_electromagnetic_event",
                    "significance": "high",
                    "quantitative_signature": {
                        "kp_index": kp_index,
                        "g_scale": event_data.get("g_scale")
                    }
                }]
            }
            processed_results.append(event)
        return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)

    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "GeomagneticStormScout_v1",
            "event_count": len(results),
            "events": results,
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Geomagnetic Storm Scout report saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Geomagnetic Storm Scout Strategy...")
    print("================================================================")
    try:
        models = ChimeraModels(config_path=CONFIG_FILE)
        prompts = ChimeraPrompts(prompt_dir=os.path.join(PROJECT_ROOT, "prompts"))
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)

    scout = GeomagneticStormScout(models, prompts)
    events = scout.find_major_storms()
    if events:
        processed_events = scout.process_events(events)
        scout.save_report(processed_events)
    
    print("\n================================================================")
    print("[SUCCESS] Geomagnetic Storm Scout Strategy completed.")
    print("================================================================")