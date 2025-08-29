# File: Test/strategies/broadspectrumsearch.py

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
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_broadspectrum.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def get_seed_events(models: ChimeraModels) -> list:
    """Identifies a list of anomalous events to serve as investigation seeds."""
    print("\n--- [PHASE 1: SEED EVENT IDENTIFICATION] ---")
    prompt = """
    Based on public web data, identify 5-7 major, unexplained **terrestrial or atmospheric** anomalous events between 1980 and 2020.
    Focus on events with widespread witness reports or significant physical evidence.
    Exclude purely deep-sea acoustic events or purely extragalactic events (like FRBs).
    Good examples include: The Phoenix Lights, The Rendlesham Forest Incident, The Belgian UFO Wave.
    Return the data as a JSON object with a single key "events" which is a list of event objects.
    Each event object must have "date", "location", and "description" keys.
    The "date" key MUST be a specific, single day in strict YYYY-MM-DD format.
    """
    print(" -> Searching for seed events...")
    response = models.query_json_pro(prompt)
    if response and "events" in response:
        print(
            f" [SUCCESS] Phase 1 complete. Found {len(response['events'])} unique seed events."
        )
        return response["events"]
    else:
        print(" [FAILURE] Phase 1 failed. Could not retrieve seed events.")
        return []


def contextual_triangulation(models: ChimeraModels, seed_events: list) -> list:
    """
    For each seed event, perform one broad search and then analyze
    the results for multiple types of corroborating phenomena.
    VERSION 2.0 - Search then Analyze
    """
    print("\n--- [PHASE 2: CONTEXTUAL TRIANGULATION (V2)] ---")
    results = []
    
    # This is the prompt for the SECOND step (analyzing the search results)
    analysis_prompt_template = """
You are a research analyst. A primary event, '{event_description}', occurred at {event_location} on {event_date}.
A broad search for other phenomena at the same time and place yielded the following raw text:
---
{search_results_text}
---
Based ONLY on the text provided, was there any mention of unusual seismic activity, widespread radio interference, unexplained atmospheric phenomena, mass UFO sightings, or major power outages?
For each keyword you find evidence for, add it to a list.
Return a JSON object with one key: "found_phenomena", which is a list of strings (e.g., ["unusual seismic activity", "major power outage"]).
If no evidence is found for any keywords, return {{"found_phenomena": []}}.
"""

    for i, event in enumerate(seed_events):
        print(
            f"\nInvestigating seed event {i+1}/{len(seed_events)}: {event['description'][:60]}..."
        )
        corroborating_evidence = []
        
        # --- STEP 1: Perform a single, open-ended grounded search ---
        search_query = f"unusual events seismic radio atmospheric power outage near {event['location']} around {event['date']}"
        print(f"  -> Performing broad-spectrum search...")
        search_results = models.query_grounded_tool(search_query)

        # --- STEP 2: Analyze the search results in a second AI call ---
        if search_results and "no significant events" not in search_results.lower():
            print("  -> Analyzing search results for significance...")
            analysis_prompt = analysis_prompt_template.format(
                event_description=event['description'],
                event_location=event['location'],
                event_date=event['date'],
                search_results_text=search_results
            )
            response = models.query_json_flash(analysis_prompt)
            
            if response and response.get("found_phenomena"):
                found_list = response["found_phenomena"]
                print(f"  ->  [HIT FOUND] Corroborating evidence found for: {', '.join(found_list)}")
                for phenomenon in found_list:
                    # We can assign a default "medium" significance for any hits found this way
                    corroborating_evidence.append(
                        {"type": phenomenon, "significance": "medium"}
                    )
        else:
            print("  -> No corroborating events found in search.")

        time.sleep(2)  # API Courtesy

        score = sum(
            {"high": 3, "medium": 2, "low": 1}.get(ev["significance"], 0)
            for ev in corroborating_evidence
        )
        event["coincidence_score"] = score
        event["corroborating_evidence"] = corroborating_evidence
        results.append(event)

    print("\n[SUCCESS] Phase 2 complete.")
    return sorted(results, key=lambda x: x["coincidence_score"], reverse=True)


def save_results(results: list):
    """Saves the final results to a JSON file."""
    print("\n--- [PHASE 3: SAVING RESULTS] ---")
    output_data = {
        "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_count": len(results),
        "strategy_used": "BroadSpectrumSearch",
        "events": results,
    }
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Analysis results saved to '{OUTPUT_FILE}'")
    except Exception as e:
        logger.error(f"Could not write output file: {e}")


if __name__ == "__main__":
    try:
        chimera_models = ChimeraModels(config_path=CONFIG_FILE)
    except ValueError as e:
        logging.critical(e)
        sys.exit(1)

    seeds = get_seed_events(chimera_models)
    if seeds:
        # Now we run the full pipeline with the filled-in functions
        final_results = contextual_triangulation(chimera_models, seeds)
        save_results(final_results)

    print(
        "\n================================================================================\nANALYSIS COMPLETE.\n================================================================================"
    )
