# File: Test/strategies/MemeticImpactAnalyzer.py

# --- [Universal Path & Import Setup] ---
import json
import logging
import os
import sys
import time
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
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "memetic_impact_report.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class MemeticImpactAnalyzer:
    def __init__(self, models: ChimeraModels):
        self.models = models

    def find_memetic_singularities(self) -> list:
        """
        Phase 1: Identify individuals whose work caused a verifiable
        paradigm shift in science, philosophy, or culture.
        """
        print("\n--- [MEMETIC ANALYZER - PHASE 1: IDENTIFYING PARADIGM SHIFTS] ---")
        prompt = """
        Based on historiometric data (citation analysis, historical records), identify 5-7 individuals whose work caused a fundamental "paradigm shift" in their field.

        For each individual, provide:
        1.  `name`: The individual's name.
        2.  `field`: Their primary field (e.g., "Physics," "Philosophy," "Religion").
        3.  `ignition_date`: The specific year their paradigm-shifting work was published or began (e.g., Einstein's "Annus Mirabilis" in 1905).
        4.  `ignition_location`: The city or region where they were located during this key period.
        5.  `description`: A brief summary of the paradigm shift they caused.

        Return a JSON object with a key "singularities".
        """
        print(" -> Searching for historical paradigm shifts...")
        response = self.models.query_json_flash(prompt)
        if response and "singularities" in response:
            singularities = response["singularities"]
            logger.info(
                f"Identified {len(singularities)} potential memetic singularities."
            )
            return singularities
        logger.warning("Could not identify any memetic singularities.")
        return []

    def check_for_simultaneous_physical_anomaly(self, singularities: list) -> list:
        """
        Phase 2: For each paradigm shift, perform a deep, grounded search for
        a correlated physical event at the moment of "memetic ignition."
        """
        print(
            "\n--- [MEMETIC ANALYZER - PHASE 2: SEARCHING FOR SIMULTANEOUS ONSET] ---"
        )
        results = []
        for person in singularities:
            print(
                f"\n -> Probing physical conditions for {person['name']}'s ignition event ({person['ignition_date']} in {person['ignition_location']})..."
            )

            search_query = f"documented unusual solar activity, major volcanic eruptions, meteorite impacts, or other significant geophysical anomalies near {person['ignition_location']} during the year {person['ignition_date']}"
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
            You are an RBI Framework analyst. A historical figure, {person['name']}, initiated a paradigm shift ({person['description']}) around {person['ignition_date']} in {person['ignition_location']}.
            A search for physical anomalies at that exact time and place yielded:
            ---
            {search_results}
            ---
            Is there a plausible, if highly speculative, link between this physical event and the "memetic ignition" of this individual, according to the RBI framework? Could this physical event be a manifestation of the same "Intersection Event" that triggered their genius?
            
            Return a JSON object with keys "plausible" (boolean) and "summary" (string).
            """
            analysis = self.models.query_json_pro(analysis_prompt)

            if analysis and analysis.get("plausible"):
                print(
                    f"  -> [!!! PARADIGM HIT !!!] Plausible physical correlation found for {person['name']}!"
                )
                print(f"     Summary: {analysis['summary']}")
                person["correlation_analysis"] = analysis
            else:
                print("  -> [INFO] Analysis did not find a plausible correlation.")

            results.append(person)
            time.sleep(2)  # API Courtesy
        return results

        # --- PASTE THE FOLLOWING METHOD HERE ---
    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "MemeticImpactAnalyzer_v1",
            "singularities_analyzed": len(results),
            "analysis": results,
        }
        try:
            with open(OUTPUT_FILE, "w") as f:
                json.dump(output_data, f, indent=4)
            logger.info(f"Memetic Impact Analyzer report saved to '{OUTPUT_FILE}'")
        except Exception as e:
            logger.error(f"Could not write output file for MemeticImpactAnalyzer: {e}")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Memetic Impact Analyzer Strategy...")
    print("================================================================")

    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
    except ValueError as e:
        logger.critical(e)
        sys.exit(1)

    analyzer = MemeticImpactAnalyzer(chimera_models)
    singularities = analyzer.find_memetic_singularities()
    if singularities:
        final_results = analyzer.check_for_simultaneous_physical_anomaly(singularities)
        analyzer.save_report(final_results)

    print("\n================================================================")
    print("[SUCCESS] Memetic Impact Analyzer Strategy completed.")
    print("================================================================")
