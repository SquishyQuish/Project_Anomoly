# File: aggregator.py
# Version 1.1 - Corrected timestamping and more robust key searching.

"""
Scout Report Aggregator v1.1
A utility to find all individual scout reports, extract the event/item
lists from each, and consolidate them into a single master file for
consumption by vector_analysis.py.
"""
import glob
import json
import logging
from datetime import datetime, timedelta, timezone
from itertools import combinations

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# This list is designed to find all possible outputs from your scout scripts.
SCOUT_REPORT_PATTERNS = [
    "report_broadspectrum.json",
    "report_eql.json",
    "analysis_results_frb.json",
    "analysis_results_meteorite.json",
    "human_anomaly_report.json",
    "memetic_impact_report.json",
    "resonant_locations_report.json",
    "report_animal_anomalies.json",
    "report_geomagnetic_storms.json",
    "report_tech_anomalies.json",
]

MASTER_SCOUT_REPORT_FILE = "analysis_results_master.json"

def run():
    """Finds all scout reports, aggregates their events, and saves a master report."""
    master_item_list = []
    
    report_files = []
    for pattern in SCOUT_REPORT_PATTERNS:
        report_files.extend(glob.glob(pattern))

    if not report_files:
        logger.error("No scout report files found. Ensure Stage 1 scripts ran successfully.")
        with open(MASTER_SCOUT_REPORT_FILE, "w") as f:
            json.dump({"events": []}, f, indent=4)
        return

    logger.info(f"Found {len(report_files)} scout reports to aggregate: {report_files}")

    for report_file in report_files:
        try:
            with open(report_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
                # *** CRITICAL FIX 2: More robust key searching ***
                # This will now correctly find the lists from HumanAnomaly and MemeticImpact.
                items = data.get("events") or \
                        data.get("resonators") or \
                        data.get("singularities") or \
                        data.get("eql_events") or \
                        data.get("meteor_events") or \
                        data.get("frb_events") or \
                        data.get("analysis") or \
                        data.get("ranked_locations")
                
                if items and isinstance(items, list):
                    master_item_list.extend(items)
                    logger.info(f"-> Added {len(items)} items from {report_file}")
                else:
                    logger.warning(f"-> No standard event/item list found in {report_file}")

        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Could not process file {report_file}: {e}")

    # Create the final master output object
    output_data = {
        # *** CRITICAL FIX 1: Use the backward-compatible UTC method ***
        "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "strategy_used": "Scout_Aggregator_v1.1",
        "total_items_aggregated": len(master_item_list),
        "events": master_item_list,
    }

    with open(MASTER_SCOUT_REPORT_FILE, "w") as f:
        json.dump(output_data, f, indent=4)

    logger.info(f"Aggregation complete. Master scout report saved to '{MASTER_SCOUT_REPORT_FILE}'")


if __name__ == "__main__":
    run()