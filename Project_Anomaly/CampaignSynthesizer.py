# File: CampaignSynthesizer.py
# Version 2.0 - Robust & Intelligent

import json
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

# --- [Universal Path & Import Setup] ---
# Ensure this script can be run from anywhere and find its dependencies
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from chimera_core import get_utc_timestamp

# --- [Configuration] ---
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Correct paths for reports in the project root
INTERSECTION_REPORT_PATH = os.path.join(PROJECT_ROOT, "intersection_analysis_report.json")
# Note: The Resonance Scout saves its report to the root, not a /reports subdir
RESONANCE_REPORT_PATH = os.path.join(PROJECT_ROOT, "resonant_locations_report.json")

# Paths for generating the new campaign
CAMPAIGNS_DIR = os.path.join(PROJECT_ROOT, "campaigns")
PROMPTS_DIR = os.path.join(PROJECT_ROOT, "prompts")
GENERATED_PROMPTS_DIR = os.path.join(CAMPAIGNS_DIR, "generated_prompts")
TARGETED_PROMPT_TEMPLATE_PATH = os.path.join(PROMPTS_DIR, "targeted_intersection_search.md")
OUTPUT_CAMPAIGN_FILE_PATH = os.path.join(CAMPAIGNS_DIR, "campaign_pass_2.json")
TARGETED_REPORT_DIR = os.path.join(PROJECT_ROOT, "reports") # Let's keep new reports tidy

class CampaignSynthesizer:
    def __init__(self):
        os.makedirs(GENERATED_PROMPTS_DIR, exist_ok=True)
        os.makedirs(TARGETED_REPORT_DIR, exist_ok=True)
        self.intersection_hits: List[Dict[str, Any]] = []

    def load_reports(self) -> bool:
        """Loads and validates the intersection analysis report."""
        logger.info("Loading intersection analysis report...")
        try:
            with open(INTERSECTION_REPORT_PATH, "r", encoding="utf-8") as f:
                report_data = json.load(f)
            
            # Use the correct key: "analysis"
            self.intersection_hits = report_data.get("analysis", [])
            
            if not self.intersection_hits:
                logger.warning("Intersection report was loaded, but contains no analysis 'hits'.")
                return False

            logger.info(f"Successfully loaded {len(self.intersection_hits)} intersection hits.")
            return True
        except FileNotFoundError:
            logger.error(f"FATAL: Required report file not found: {INTERSECTION_REPORT_PATH}")
            return False
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse or read key from {INTERSECTION_REPORT_PATH}: {e}")
            return False

    def select_prime_target(self) -> Optional[Dict[str, Any]]:
        """
        Selects the most promising intersection hit to investigate further.
        Logic: Choose the hit associated with the highest Psi (Ψ) score.
        """
        if not self.intersection_hits:
            return None

        logger.info("Selecting prime target for reflexive analysis...")
        
        # Sort the hits by the psi_total of their resonant location, descending
        sorted_hits = sorted(
            self.intersection_hits,
            key=lambda hit: hit.get("resonant_location", {}).get("psi_total", 0),
            reverse=True
        )
        
        prime_target = sorted_hits[0]
        loc_name = prime_target.get("resonant_location", {}).get("location_name", "Unknown")
        psi_score = prime_target.get("resonant_location", {}).get("psi_total", 0)

        logger.info(f"Prime target selected: Intersection near '{loc_name}' (Ψ Score: {psi_score:.2f})")
        return prime_target

    def generate_targeted_prompt(self, target_hit: Dict[str, Any]) -> Optional[str]:
        """
        Generates a new, specific prompt file for a deep-dive investigation.
        """
        logger.info("Generating new targeted prompt file...")
        try:
            with open(TARGETED_PROMPT_TEMPLATE_PATH, "r", encoding="utf-8") as f:
                template = f.read()
        except FileNotFoundError:
            logger.error(f"FATAL: Could not load template prompt: {TARGETED_PROMPT_TEMPLATE_PATH}")
            return None

        # Extract data needed for the prompt
        location_name = target_hit.get("resonant_location", {}).get("location_name")
        intersection_date_str = target_hit.get("intersection_date_utc")
        primary_event = target_hit.get("intersecting_vector", [{}])[0]
        phenomenon_type = primary_event.get("corroborating_evidence", [{}])[0].get("type", "unexplained phenomena")

        if not all([location_name, intersection_date_str, phenomenon_type]):
            logger.error("Prime target is missing key data needed for prompt generation.")
            return None

        # Create a +/- 3 day window for the deep search
        intersection_date = datetime.fromisoformat(intersection_date_str)
        date_start = (intersection_date - timedelta(days=3)).strftime('%Y-%m-%d')
        date_end = (intersection_date + timedelta(days=3)).strftime('%Y-%m-%d')

        prompt_content = template.format(
            location=location_name,
            date_range_start=date_start,
            date_range_end=date_end,
            phenomenon_type=phenomenon_type,
        )

        # Create a unique filename for the generated prompt
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        prompt_filename = f"generated_prompt_{timestamp}.md"
        # Relative path for the campaign file
        relative_prompt_path = os.path.join("campaigns", "generated_prompts", prompt_filename)
        # Absolute path for writing the file
        absolute_prompt_path = os.path.join(PROJECT_ROOT, relative_prompt_path)

        with open(absolute_prompt_path, "w", encoding="utf-8") as f:
            f.write(prompt_content)

        logger.info(f"Generated new targeted prompt: {absolute_prompt_path}")
        return relative_prompt_path # Return the relative path for the campaign file

    def generate_campaign_file(self, prompt_file_path: Optional[str]):
        """Creates the campaign_pass_2.json file with the new deep-dive task."""
        tasks = []
        if prompt_file_path:
            # Define the output report path for the new targeted search
            output_report_path = os.path.join("reports", f"targeted_report_{datetime.now().strftime('%Y%m%d')}.json")
            
            task = {
                "script": "strategies/TargetedSearch.py",
                "args": [
                    "--prompt-file", prompt_file_path,
                    "--output-file", output_report_path
                ]
            }
            tasks.append(task)
        else:
            logger.warning("No new prompt was generated, so the second pass campaign will have no tasks.")

        campaign = {
            "campaign_name": "Reflexive Campaign - Pass 2 (Targeted)",
            "stages": [{
                "name": "Targeted Deep-Dive Analysis",
                "mode": "sequential",
                "tasks": tasks,
            }],
        }

        with open(OUTPUT_CAMPAIGN_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(campaign, f, indent=4)

        logger.info(f"SUCCESS: New campaign file created at '{OUTPUT_CAMPAIGN_FILE_PATH}'")

    def run(self):
        """Executes the full synthesis process."""
        print("\n--- [CAMPAIGN SYNTHESIZER v2.0] ---")
        if self.load_reports():
            prime_target = self.select_prime_target()
            if prime_target:
                new_prompt_path = self.generate_targeted_prompt(prime_target)
                self.generate_campaign_file(new_prompt_path)
            else:
                logger.warning("No valid targets found in the report. Cannot generate Pass 2.")
                self.generate_campaign_file(None) # Generate an empty campaign file
        else:
            logger.error("Synthesis failed due to inability to load reports.")
            self.generate_campaign_file(None) # Generate an empty campaign file
        print("--- [SYNTHESIS COMPLETE] ---")


if __name__ == "__main__":
    synthesizer = CampaignSynthesizer()
    synthesizer.run()