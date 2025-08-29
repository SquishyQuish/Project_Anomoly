# File: vector_analysis.py

import json
import logging
import sys
import time
from datetime import datetime, timedelta, timezone
from itertools import combinations

# Import the new core services
from chimera_core import ChimeraModels, ChimeraPrompts

# --- Configuration ---
INPUT_FILE = "analysis_results_master.json"
OUTPUT_FILE = "vector_report.json"
MIN_SCORE_FOR_VECTOR = 3
MAX_DAYS_BETWEEN_EVENTS = 400
MAX_VECTORS_TO_ANALYZE = 250 # <-- ADD THIS LINE

# --- Basic Logging Setup ---
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


# --- [PHASE 3: AGENTIC SIGNATURE QUANTIFICATION] ---
def agentic_quantify_signatures(
    vectors: list, models: ChimeraModels, prompts: ChimeraPrompts
) -> list:
    """
    Finds quantitative signatures for events using a live, grounded toolchain.
    """
    print("\n--- [PHASE 3: AGENTIC SIGNATURE QUANTIFICATION (LIVE)] ---")
    query_gen_prompt = prompts.get("generate_grounded_query.md")
    data_extract_prompt = prompts.get("extract_data_from_tool_output.md")

    if not query_gen_prompt or not data_extract_prompt:
        logger.error("Missing a required prompt template for agentic quantification.")
        return vectors

    for i, vector in enumerate(vectors):
        print(f" -> Quantifying {len(vector)}-point Vector {i+1}/{len(vectors)}...")
        for event in vector:
            # We only need to quantify if there's no pre-existing quantitative data
            if event.get("corroborating_evidence") and not event[
                "corroborating_evidence"
            ][0].get("quantitative_signature"):
                evidence = event["corroborating_evidence"][0]

                # Step 1: Generate a natural language search query (LITE MODEL)
                print(f"  -> Planning grounded query for '{evidence['type']}'...")
                plan_prompt = query_gen_prompt.format(
                    event_type=evidence["type"],
                    location=event["location"],
                    date=event["date"],
                )
                query_plan = models.query_json_lite(plan_prompt) # <-- USE LITE

                if not query_plan or "query" not in query_plan:
                    logger.warning("    -> Could not generate a valid search query.")
                    continue

                # Step 2: Execute the grounded query (FULL MODEL - UNCHANGED)
                tool_output = models.query_grounded_tool(query_plan["query"])

                if not tool_output:
                    logger.warning("    -> Grounded tool returned no output.")
                    continue

                # Step 3: Extract structured data from the tool's output (LITE MODEL)
                print("    -> Extracting data from search results...")
                extract_prompt = data_extract_prompt.format(tool_output=tool_output)
                final_signature = models.query_json_lite(extract_prompt) # <-- USE LITE

                if final_signature and final_signature.get("signature"):
                    evidence["quantitative_signature"] = final_signature["signature"]
                    print(
                        f"    -> [SUCCESS] Extracted signature: {final_signature['signature']}"
                    )
                else:
                    print(
                        "    -> [INFO] Could not extract a signature from the tool output."
                    )

                time.sleep(1)  # API Courtesy
            else:
                print(
                    f"  -> Skipping quantification for '{event['description'][:40]}...' (data already present)."
                )

    print("\n[SUCCESS] Signature quantification complete.")
    return vectors


# --- [UNCHANGED LOGIC: load_analysis_results, identify_vectors, etc.] ---


def load_analysis_results():
    print("--- [PHASE 1: INGESTING ANALYSIS RESULTS] ---")
    try:
        with open(INPUT_FILE, "r") as f:
            data = json.load(f)
    except Exception as e:
        logger.critical(f"Could not read or parse '{INPUT_FILE}': {e}")
        return []
    all_events = data.get("events", [])
    high_score_events = [
        e for e in all_events if e.get("coincidence_score", 0) >= MIN_SCORE_FOR_VECTOR
    ]
    sanitized_events = []
    for event in high_score_events:
        try:
            event["parsed_date"] = datetime.fromisoformat(event["date"].split("T")[0])
            sanitized_events.append(event)
        except (ValueError, KeyError):
            logger.warning(
                f"Skipping event with invalid or missing date: {event.get('description', 'N/A')}"
            )
            continue
    sorted_events = sorted(sanitized_events, key=lambda x: x["parsed_date"])
    print(
        f"[SUCCESS] Loaded {len(all_events)} events, proceeding with {len(sorted_events)} high-score, valid-date events."
    )
    return sorted_events


def identify_multidimensional_vectors(events, max_vector_size=4):
    """
    Identifies potential vectors of different dimensions (2, 3, 4 events).
    A vector is valid if the time between its first and last event is within the threshold.
    """
    print("\n--- [PHASE 2: IDENTIFYING MULTIDIMENSIONAL VECTORS] ---")
    all_vectors = []
    
    # We iterate from the most significant (largest) vector size down to the smallest.
    for vector_size in range(max_vector_size, 1, -1):
        print(f" -> Searching for {vector_size}-point vectors...")
        found_count = 0
        
        # Use itertools.combinations to find all unique sets of the desired size
        for event_combo in combinations(events, vector_size):
            # Sort the combination by date to easily find the start and end
            sorted_combo = sorted(event_combo, key=lambda x: x["parsed_date"])
            
            first_event_date = sorted_combo[0]["parsed_date"]
            last_event_date = sorted_combo[-1]["parsed_date"]
            
            time_delta = abs((last_event_date - first_event_date).days)
            
            # Check if the entire event chain fits within the time window
            if 0 < time_delta <= MAX_DAYS_BETWEEN_EVENTS:
                # The vector is the sorted combination itself
                all_vectors.append(list(sorted_combo))
                found_count += 1
                
        print(f"    -> Found {found_count} potential {vector_size}-point vectors.")

    # Add a simple log to show the total count
    total_found = len(all_vectors)
    print(f"\n[SUCCESS] Identified a total of {total_found} potential vectors (2, 3, and 4-point).")
    
    # Optional: Sort all found vectors by their significance (size) and then date
    all_vectors.sort(key=lambda v: (len(v), v[0]['parsed_date']), reverse=True)
    
    return all_vectors

def analyze_null_shadows(vectors, models: ChimeraModels, prompts: ChimeraPrompts):
    """
    Analyzes the "null shadow" for each segment of a multi-point vector.
    For a 3-point vector (A->B->C), it checks the midpoint of A-B and B-C.
    """
    print("\n--- [PHASE 4: NULL SHADOW ANALYSIS (N-DIMENSIONAL)] ---")
    null_prompt_template = prompts.get("verify_null_event.md")
    if not null_prompt_template:
        logger.error("Null event prompt template not found. Skipping shadow analysis.")
        return vectors

    for i, vector in enumerate(vectors):
        print(f" -> Analyzing Null Shadow for {len(vector)}-point Vector {i+1}/{len(vectors)}...")
        
        # The vector is already sorted by date. We iterate through consecutive pairs.
        for j in range(len(vector) - 1):
            event1 = vector[j]
            event2 = vector[j+1]

            mid_date = (
                event1["parsed_date"]
                + (event2["parsed_date"] - event1["parsed_date"]) / 2
            )
            mid_location = f"the geographic midpoint between {event1['location']} and {event2['location']}"
            
            print(f"    -> Probing segment: '{event1['description'][:20]}...' to '{event2['description'][:20]}...'")

            prompt = null_prompt_template.format(
                location=mid_location,
                date_start=(mid_date - timedelta(days=15)).strftime("%Y-%m-%d"),
                date_end=(mid_date + timedelta(days=15)).strftime("%Y-%m-%d"),
            )
            
            response = models.query_json_flash(prompt)

            if response:
                # Store the analysis in a structured way within the vector
                if "segment_analysis" not in vector[0]:
                    vector[0]["segment_analysis"] = []
                
                analysis_result = {
                    "segment": f"{j+1}_of_{len(vector)-1}",
                    "endpoints": [event1['description'], event2['description']],
                    "null_shadow_report": response
                }
                vector[0]["segment_analysis"].append(analysis_result)
                
                print(
                    f"       -> Null Event Confirmed: {response.get('null_event_confirmed')} (Confidence: {response.get('confidence_score')})"
                )
            else:
                print("       -> Failed to get null analysis for this segment.")

            time.sleep(1) # API Courtesy

    print("\n[SUCCESS] Null shadow analysis complete.")
    return vectors

def save_vector_report(vectors):
    print("\n--- [PHASE 5: SAVING VECTOR REPORT] ---")
    for vector in vectors:
        for event in vector:
            if "parsed_date" in event:
                del event["parsed_date"]
    output_data = {
        "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "vector_count": len(vectors),
        "vectors": vectors,
    }
    try:
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=4)
        print(f"[SUCCESS] Vector analysis report saved to '{OUTPUT_FILE}'")
    except Exception as e:
        logger.error(f"Could not write vector report file: {e}")


# --- [Main Execution Block] ---
if __name__ == "__main__":
    try:
        models = ChimeraModels()
        prompts = ChimeraPrompts()
    except ValueError as e:
        logger.critical(e)
        sys.exit(1)

    events = load_analysis_results()
    if events:
        potential_vectors = identify_multidimensional_vectors(events)
        
        # --- FIX: Add the vector capping logic here ---
        if len(potential_vectors) > MAX_VECTORS_TO_ANALYZE:
            print(f"\n[INFO] Found {len(potential_vectors)} vectors. Capping analysis to the top {MAX_VECTORS_TO_ANALYZE} most significant vectors.")
            # The list is already sorted by size (descending), so we just slice it
            vectors_to_analyze = potential_vectors[:MAX_VECTORS_TO_ANALYZE]
        else:
            vectors_to_analyze = potential_vectors
        # --- End of fix ---

        quantified_vectors = agentic_quantify_signatures(
            vectors_to_analyze, models, prompts  # <-- Pass the capped list
        )
        final_vectors = analyze_null_shadows(quantified_vectors, models, prompts)
        save_vector_report(final_vectors)

    print(
        "\n================================================================================\nVECTOR ANALYSIS COMPLETE.\n================================================================================"
    )
