# File: Test/strategies/HumanAnomalyScout.py

# --- [Universal Path & Import Setup] ---
import json
import logging
import os
import sys
import time
from typing import Optional
from datetime import datetime, timedelta, timezone
from itertools import combinations

# The clean "FRB Method" to find the project root ('Test' directory)
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)

# The ONE LINE that solves the import error
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Now that Python knows where to look, the import works directly
from chimera_core import ChimeraModels

# --- [End of Setup] ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "human_anomaly_report.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class HumanAnomalyScout:
    def __init__(self, models: ChimeraModels):
        self.models = models

    def find_neurological_resonators(self) -> list:
        """
        Phase 1: Find documented cases of individuals with extraordinary,
        unexplained cognitive abilities (e.g., savants).
        """
        print(
            "\n--- [HUMAN ANOMALY SCOUT - PHASE 1: IDENTIFYING NEUROLOGICAL RESONATORS] ---"
        )
        prompt = """
        Based on documented scientific and historical records, identify 5-7 compelling cases of individuals who exhibited extraordinary cognitive abilities (savantism, prodigious calculation, etc.), particularly those with a known "sudden" or "acquired" onset.
        For each individual, provide their name, the approximate date their abilities manifested (YYYY-MM-DD format), the location where they lived at that time, and a brief description of their abilities.
        Return a JSON object with a key "resonators" containing a list of these individuals. Each object in the list MUST contain the keys 'name', 'date', 'location', and 'description'.
        """
        print(" -> Searching for cases of acquired savantism and other prodigies...")
        response = self.models.query_json_flash(prompt)
        if response and "resonators" in response:
            resonators = response["resonators"]
            logger.info(
                f"Identified {len(resonators)} potential neurological resonators."
            )
            return resonators
        logger.warning("Could not identify any neurological resonators.")
        return []

    def _get_missing_date(self, name: str) -> Optional[str]:
        """
        Targeted follow-up query to fetch a missing date for an individual.
        """
        print(f"  -> [INFO] Attempting to fetch missing date for {name}...")
        prompt = f"What was the approximate date that {name} suddenly acquired their savant-like abilities? Provide only the date in YYYY-MM-DD format. If the exact day or month is unknown, estimate to the year (YYYY-01-01)."
        date_response = self.models.query_text(prompt)
        if date_response:
            # Basic validation could be added here
            print(f"  -> [SUCCESS] Found date for {name}: {date_response.strip()}")
            return date_response.strip()
        print(f"  -> [FAIL] Could not find a date for {name}.")
        return None

    def check_for_simultaneous_onset(self, resonators: list) -> list:
        """
        Phase 2: For each identified individual, check for a correlated
        physical anomalous event at the time their abilities manifested.
        """
        print(
            "\n--- [HUMAN ANOMALY SCOUT - PHASE 2: CHECKING FOR SIMULTANEOUS ONSET] ---"
        )
        results = []
        for person in resonators:
            name = person.get("name", "Unknown Individual")
            date = person.get("date")  # Check for existence first
            location = person.get("location")
            description = person.get("description", "No description provided")

            # --- FIX: Self-Correction Logic ---
            # If the date is missing from the initial query, try to get it now.
            if not date:
                date = self._get_missing_date(name)
                person["date"] = date  # Update the dictionary with the new info

            # Now, skip only if both initial and follow-up queries failed.
            if not date or not location:
                print(
                    f"\n -> Skipping '{name}' due to missing essential information even after retry."
                )
                person["correlation_analysis"] = {
                    "plausible": False,
                    "summary": "Skipped due to missing critical data (date/location) after follow-up query.",
                }
                results.append(person)
                continue

            print(
                f"\n -> Investigating onset for {name} around {date} in {location}..."
            )

            search_query = f"documented unusual geophysical or atmospheric events near {location} around the date {date}"
            search_results = self.models.query_grounded_tool(search_query)

            person["correlation_analysis"] = {
                "plausible": False,
                "summary": "No correlated physical events found.",
            }

            if not search_results or "no significant events" in search_results.lower():
                print(
                    "  -> [INFO] No correlated physical events found in grounded search."
                )
                results.append(person)
                continue

            analysis_prompt = f"""
            You are an RBI Framework analyst. A person named {name} suddenly developed extraordinary abilities ({description}) around {date} in {location}.
            A search for physical events at that exact time and place yielded:
            ---
            {search_results}
            ---
            Is there a plausible, if speculative, link between these physical events and the onset of the person's abilities, according to the RBI framework? Could this physical event be a manifestation of the same "Intersection Event" that triggered their genius?
            
            Return a JSON object with keys "plausible" (boolean) and "summary" (string).
            """
            analysis = self.models.query_json_pro(analysis_prompt)

            if analysis and analysis.get("plausible"):
                print(
                    f"  -> [!!! CRITICAL HIT !!!] Plausible correlation found for {name}!"
                )
                print(
                    f"     Summary: {analysis.get('summary', 'No summary provided.')}"
                )
                person["correlation_analysis"] = analysis
            else:
                print("  -> [INFO] Analysis did not find a plausible correlation.")

            results.append(person)
            time.sleep(2)  # API Courtesy
        return results

    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "HumanAnomalyScout_v2_self_correcting",
            "resonators_analyzed": len(results),
            "analysis": results,
        }
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Human Anomaly Scout report saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Human Anomaly Scout Strategy...")
    print("================================================================")

    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
    except ValueError as e:
        logger.critical(e)
        sys.exit(1)

    scout = HumanAnomalyScout(chimera_models)
    resonators = scout.find_neurological_resonators()
    if resonators:
        final_results = scout.check_for_simultaneous_onset(resonators)
        scout.save_report(final_results)

    print("\n================================================================")
    print("[SUCCESS] Human Anomaly Scout Strategy completed.")
    print("================================================================")
