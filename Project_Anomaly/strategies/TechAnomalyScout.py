# File: strategies/TechAnomalyScout.py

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
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_tech_anomalies.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class TechAnomalyScout:
    def __init__(self, models: ChimeraModels, prompts: ChimeraPrompts):
        self.models = models
        self.prompts = prompts

    def find_major_glitches(self) -> list:
        """Finds documented cases of large-scale, unexplained technological failures."""
        print("\n--- [TECH ANOMALY SCOUT - PHASE 1: FINDING GLITCHES] ---")
        prompt_template = self.prompts.get("find_tech_anomalies.md")
        if not prompt_template:
            logger.error("Could not load 'find_tech_anomalies.md' prompt.")
            return []
            
        print(" -> Searching for major technological anomaly events...")
        response = self.models.query_json_flash(prompt_template)
        if response and "tech_anomalies" in response:
            events = response["tech_anomalies"]
            logger.info(f"Identified {len(events)} major tech anomaly events.")
            return events
        logger.warning("Could not identify any major tech anomaly events.")
        return []

    def process_events(self, events: list) -> list:
        """Processes raw glitch data into the standard analysis format."""
        processed_results = []
        for event_data in events:
            # Scoring logic based on the scale of the impact
            impact_score = event_data.get("impact_scale", 0)
            score = 5 + (impact_score * 2) # A global event (scale 5) gets a score of 15
            
            event = {
                "date": event_data.get("date"),
                "location": event_data.get("scope", "Global"),
                "description": f"Major Tech Anomaly: {event_data.get('event_description')}",
                "coincidence_score": score,
                "corroborating_evidence": [{
                    "type": "anomalous_technological_event",
                    "significance": "high",
                    "quantitative_signature": {
                        "systems_affected": event_data.get("systems_affected"),
                        "impact_scale": impact_score
                    }
                }]
            }
            processed_results.append(event)
        return sorted(processed_results, key=lambda x: x["coincidence_score"], reverse=True)

    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "TechAnomalyScout_v1",
            "event_count": len(results),
            "events": results,
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Tech Anomaly Scout report saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Tech Anomaly Scout Strategy...")
    print("================================================================")
    try:
        models = ChimeraModels(config_path=CONFIG_FILE)
        prompts = ChimeraPrompts(prompt_dir=os.path.join(PROJECT_ROOT, "prompts"))
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)

    scout = TechAnomalyScout(models, prompts)
    events = scout.find_major_glitches()
    if events:
        processed_events = scout.process_events(events)
        scout.save_report(processed_events)
    
    print("\n================================================================")
    print("[SUCCESS] Tech Anomaly Scout Strategy completed.")
    print("================================================================")