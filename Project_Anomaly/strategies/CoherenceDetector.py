# File: Test/strategies/CoherenceDetector.py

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

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "coherence_events_report.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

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

class CoherenceDetector:
    def __init__(self, models: ChimeraModels):
        self.models = models

    def find_mass_psychological_events(self) -> list:
        """
        Phase 1: Identify historical events where a large population
        experienced a shared, inexplicable psychological phenomenon.
        """
        print(
            "\n--- [COHERENCE DETECTOR - PHASE 1: FINDING MASS PSYCHOLOGICAL EVENTS] ---"
        )
        prompt = """
        Based on historical, sociological, and fortean records, identify 5-7 documented "Mass Psychological Events" or instances of widespread, anomalous shared experience.

        Focus on events that are not easily explained by conventional means. Examples could include:
        - The Dancing Plague of 1518 in Strasbourg.
        - The Tanganyika Laughter Epidemic of 1962.
        - Widespread, specific prophetic dreams preceding a major disaster.
        - The "Fatima Prophecies" or other mass visionary experiences.

        For each event, provide its name, date (YYYY-MM-DD format), location, and a brief description of the shared anomalous experience.
        Return a JSON object with a key "coherence_events".
        """
        print(" -> Searching for historical mass psychological events...")
        response = self.models.query_json_flash(prompt)
        if response and "coherence_events" in response:
            events = response["coherence_events"]
            logger.info(f"Identified {len(events)} potential coherence events.")
            return events
        logger.warning("Could not identify any coherence events.")
        return []

    def check_for_simultaneous_physical_anomaly(self, events: list) -> list:
        """
        Phase 2: For each Coherence Event, search for a correlated
        physical trigger.
        """
        print(
            "\n--- [COHERENCE DETECTOR - PHASE 2: SEARCHING FOR PHYSICAL TRIGGERS] ---"
        )
        results = []
        for event in events:
            print(
                f"\n -> Probing physical conditions for the {event['name']} ({event['date']})..."
            )

            search_query = f"documented major solar flares, meteorite near-misses, extreme volcanic activity, or novel atmospheric phenomena during {event['date']}"
            search_results = self.models.query_grounded_tool(search_query)

            event["correlation_analysis"] = {
                "plausible": False,
                "summary": "No correlated physical events found.",
            }

            if not search_results or "no significant events" in search_results.lower():
                print(
                    "  -> [INFO] No correlated physical triggers found in grounded search."
                )
                results.append(event)
                continue

            analysis_prompt = f"""
            You are an RBI Framework analyst. A mass psychological event, the "{event['name']}", occurred around {event['date']}.
            A search for physical anomalies at that time yielded: {search_results}.
            
            According to the RBI framework, could this physical event have been the "strike" that caused a widespread, low-energy "ringing" in the collective human consciousness, manifesting as the observed shared anomalous experience?
            
            Return a JSON object with keys "plausible" (boolean) and "summary" (string).
            """
            analysis = self.models.query_json_pro(analysis_prompt)

            if analysis and analysis.get("plausible"):
                print(
                    f"  -> [!!! COHERENCE HIT !!!] Plausible physical trigger found for {event['name']}!"
                )
                print(f"     Summary: {analysis['summary']}")
                event["correlation_analysis"] = analysis
            else:
                print("  -> [INFO] Analysis did not find a plausible correlation.")

            results.append(event)
            time.sleep(2)  # API Courtesy
        return results

    def save_report(self, results: list):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "CoherenceDetector_v1",
            "events_analyzed": len(results),
            "analysis": results,
        }
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Coherence Detector report saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Coherence Detector Strategy...")
    print("================================================================")

    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
    except ValueError as e:
        logger.critical(e)
        sys.exit(1)

    detector = CoherenceDetector(chimera_models)
    events = detector.find_mass_psychological_events()
    if events:
        final_results = detector.check_for_simultaneous_physical_anomaly(events)
        detector.save_report(final_results)

    print("\n================================================================")
    print("[SUCCESS] Coherence Detector Strategy completed.")
    print("================================================================")
