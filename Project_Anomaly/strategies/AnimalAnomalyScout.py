# File: strategies/AnimalAnomalyScout.py

import json
import logging
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from itertools import combinations

# --- [Universal Path & Import Setup] ---
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from chimera_core import ChimeraModels, ChimeraPrompts
# --- [End of Setup] ---

# --- IMPORTANT: Force UTF-8 Output for this subprocess ---
# This ensures that any print() statements or logging output from this script
# are encoded as UTF-8, preventing UnicodeDecodeErrors in the parent process (Supervisor).
try:
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except AttributeError:
    # Fallback for Python versions older than 3.7 or environments where reconfigure is not available
    # This manually reopens stdout/stderr with UTF-8 encoding.
    sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)
    sys.stderr = open(sys.stderr.fileno(), mode='w', encoding='utf-8', buffering=1)
except Exception as e:
    # Catch any other potential errors during reconfiguration
    # This print statement will also try to use the possibly problematic encoding first.
    print(f"[CRITICAL WARNING] Could not reconfigure stdout/stderr to UTF-8: {e}", file=sys.stderr)
# --- End of UTF-8 Output Force ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_animal_anomalies.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class AnimalAnomalyScout:
    def __init__(self, models: ChimeraModels, prompts: ChimeraPrompts):
        self.models = models
        self.prompts = prompts

    def find_anomalous_behavior_events(self) -> list:
        """Finds documented cases of large-scale anomalous animal behavior."""
        print("\n--- [ANIMAL ANOMALY SCOUT - PHASE 1: FINDING EVENTS] ---")
        prompt_template = self.prompts.get("find_animal_anomaly_events.md")
        if not prompt_template:
            logger.error("Could not load 'find_animal_anomaly_events.md' prompt.")
            return []
            
        print(" -> Searching for anomalous animal behavior events...")
        response = self.models.query_json_flash(prompt_template)
        if response and "animal_events" in response:
            events = response["animal_events"]
            logger.info(f"Identified {len(events)} potential animal anomaly events.")
            return events
        logger.warning("Could not identify any animal anomaly events.")
        return []

    def process_events(self, events: list) -> list:
        """Processes raw events into the standard analysis format."""
        processed_results = []
        for event_data in events:
            # A simple scoring logic based on the scale of the event
            score = 5 
            if "mass" in event_data.get("description", "").lower():
                score += 3
            if "unexplained" in event_data.get("description", "").lower():
                score += 2
            
            event = {
                "date": event_data.get("date"),
                "location": event_data.get("location", "Unknown Location"),
                "description": f"Anomalous Animal Behavior: {event_data.get('description')}",
                "coincidence_score": score,
                "corroborating_evidence": [{
                    "type": "anomalous_biological_event",
                    "significance": "high", # These are intrinsically significant
                    "quantitative_signature": {
                        "species_affected": event_data.get("species"),
                        "estimated_number": event_data.get("estimated_number")
                    }
                }]
            }
            processed_results.append(event)
        return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)

    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "AnimalAnomalyScout_v1",
            "event_count": len(results),
            "events": results,
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Animal Anomaly Scout report saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Animal Anomaly Scout Strategy...")
    print("================================================================")
    try:
        models = ChimeraModels(config_path=CONFIG_FILE)
        prompts = ChimeraPrompts(prompt_dir=os.path.join(PROJECT_ROOT, "prompts"))
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)

    scout = AnimalAnomalyScout(models, prompts)
    events = scout.find_anomalous_behavior_events()
    if events:
        processed_events = scout.process_events(events)
        scout.save_report(processed_events)
    
    print("\n================================================================")
    print("[SUCCESS] Animal Anomaly Scout Strategy completed.")
    print("================================================================")