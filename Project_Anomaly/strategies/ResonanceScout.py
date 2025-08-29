# File: Backup/strategies/ResonanceScout.py
# CORRECTED AND STANDARDIZED VERSION

import json
import logging
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from itertools import combinations

# --- [Universal Path & Import Setup] ---
# The clean "FRB Method" to find the project root
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)

# The ONE LINE that solves the import error
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Now that Python knows where to look, the import works directly
# Assuming chimera_core.py is in PROJECT_ROOT
from chimera_core import ChimeraModels, ChimeraPrompts
# Assuming rbi_calculator.py is in PROJECT_ROOT
from rbi_calculator import RBICalculator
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
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "resonant_locations_report.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def find_resonant_locations(models: ChimeraModels) -> list:
    """
    Phase 1 of the RBI search: Find candidate locations that fit the
    "Primed Substrate" profile.
    """
    print("\n--- [RBI SCOUT - PHASE 1: FINDING RESONANT LOCATIONS] ---")
    prompt = """
    Based on your knowledge of geology, geophysics, and anomalous phenomena, identify 5-7 locations on Earth known for both unusual geological properties (like bimetallic deposits, high quartz content, significant telluric currents) AND a history of unexplained luminous phenomena (e.g., "spooklights"). For each location, provide its name, country, and a brief justification for why it's a candidate "resonant location" according to the Resonant Brane-Intersection framework. Return a JSON object with a key "resonant_locations" containing a list of objects. Each object must have the keys: "location_name", "country", "justification".
    """
    print(" -> Searching for candidate resonant locations...")
    response = models.query_json_pro(prompt)
    if response and "resonant_locations" in response:
        locations = response["resonant_locations"]
        print(f"[SUCCESS] Identified {len(locations)} candidate resonant locations.")
        return locations
    print("[FAILURE] Could not identify resonant locations.")
    return []


def calculate_resonance_for_locations(
    locations: list,
    models: ChimeraModels,
    prompts: ChimeraPrompts,
    calculator: RBICalculator,
) -> list:
    """
    For each candidate location, find quantitative factors and
    calculate a precise Resonance Factor (Psi).
    """
    print("\n--- [RBI SCOUT - PHASE 2: CALCULATING RESONANCE (Psi)] ---")

    normalization_prompt_template = prompts.get("normalize_rbi_factors.md")
    if not normalization_prompt_template:
        logger.error("FATAL: Normalization prompt 'normalize_rbi_factors.md' not found. Cannot proceed.")
        return locations

    for loc in locations:
        print(f"\n -> Probing {loc['location_name']} for quantitative factors...")

        search_query = f"quantitative geophysical and atmospheric data for {loc['location_name']}, {loc['country']}"
        search_results = models.query_grounded_tool(search_query)

        # Initialize default values
        loc["geo_factor"] = 1.0
        loc["atm_factor"] = 1.0
        loc["supporting_evidence"] = "No quantitative data found in initial search."

        if search_results:
            prompt = normalization_prompt_template.format(
                location_name=loc["location_name"], search_results=search_results
            )
            factors = models.query_json_flash(prompt)

            if factors and isinstance(factors, dict):
                loc["geo_factor"] = factors.get("geo_factor", 1.0)
                loc["atm_factor"] = factors.get("atm_factor", 1.0)
                loc["supporting_evidence"] = (
                    f"Extracted geo_factor: {loc['geo_factor']}, atm_factor: {loc['atm_factor']}"
                )
            else:
                 print(f"  -> [INFO] Could not normalize factors for {loc['location_name']}. Using defaults.")

        # *** CRITICAL FIX ***
        # Calculate resonance using the official calculator and store it
        # under the single, canonical key: "psi_total".
        calculated_psi = calculator.calculate_resonance(
            geo_factor=loc["geo_factor"], atm_factor=loc["atm_factor"]
        )
        loc["psi_total"] = calculated_psi

        print(
            f"  -> [SUCCESS] Calculated Resonance Factor (Psi) for {loc['location_name']}: {loc['psi_total']:.2f}"
        )

        time.sleep(2) # API courtesy delay

    # Return the locations sorted by the official resonance factor
    return sorted(locations, key=lambda x: x.get("psi_total", 0.0), reverse=True)


def save_report(report_data):
    """Saves the final report."""
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(report_data, f, indent=4)
        logger.info(f"Resonant Locations report saved to '{OUTPUT_FILE}'")
    except Exception as e:
        logger.error(f"Could not write report file: {e}")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing RBI Resonance Scout Strategy (v2 - Quantitative)...")
    print("================================================================")

    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
        PROMPTS_DIR = os.path.join(PROJECT_ROOT, "prompts")
        chimera_prompts = ChimeraPrompts(prompt_dir=PROMPTS_DIR)
        rbi_calculator = RBICalculator()
    except (ValueError, FileNotFoundError, ImportError) as e:
        logger.critical(f"Failed to initialize critical components: {e}")
        sys.exit(1)

    candidate_locations = find_resonant_locations(chimera_models)

    if candidate_locations:
        # *** CRITICAL FIX ***
        # The redundant loop that added the incorrect "rbi_score" key has been REMOVED.
        # We now pass the clean candidate_locations directly to the calculation function.
        verified_locations = calculate_resonance_for_locations(
            candidate_locations, chimera_models, chimera_prompts, rbi_calculator
        )

        report = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "ResonanceScout_v2.1_Standardized",
            "ranked_locations": verified_locations,
        }
        save_report(report)

    print("\n================================================================")
    print("[SUCCESS] RBI Resonance Scout Strategy completed.")
    print("================================================================")