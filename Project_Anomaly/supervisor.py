# File: supervisor.py
# Version 2.0 - With Kp-Index Vigilance Trigger

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

# --- Configuration ---
STRATEGY_DIR = "strategies"
REPORTS_DIR = "reports"
CAMPAIGNS_DIR = "campaigns"
GENERATED_PROMPTS_DIR = os.path.join(CAMPAIGNS_DIR, "generated_prompts")
SYNTHESIZER_SCRIPT = "CampaignSynthesizer.py"
KP_INDEX_REPORT = "report_kp_index.json"
KP_TRIGGER_THRESHOLD = 7


def run_script(script_path, args=[]):
    """Runs a python script as a subprocess and handles its output."""
    print(
        f"\n--- [SUPERVISOR] Executing: {os.path.basename(script_path)} {' '.join(args)} ---"
    )
    if os.path.dirname(script_path) == "":
        if os.path.exists(os.path.join(STRATEGY_DIR, script_path)):
            script_path = os.path.join(STRATEGY_DIR, script_path)

    if not os.path.exists(script_path):
        print(f"[FATAL SUPERVISOR ERROR] Script not found: '{script_path}'")
        return False

    try:
        command = [sys.executable, script_path] + args
        result = subprocess.run(
            command, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        print(result.stdout)
        if result.stderr:
            print(
                f"--- STDERR from {os.path.basename(script_path)} ---\n{result.stderr}"
            )
        print(
            f"--- [SUPERVISOR] Finished script: {os.path.basename(script_path)} with exit code 0 ---"
        )
        return True
    except subprocess.CalledProcessError as e:
        print(
            f"[FATAL SUPERVISOR ERROR] Script '{os.path.basename(script_path)}' failed with exit code {e.returncode}."
        )
        print(f"--- STDOUT ---\n{e.stdout}")
        print(f"--- STDERR ---\n{e.stderr}")
        return False

def run_kp_vigilance_check():
    """
    Checks the daily Kp-index and triggers a targeted search if it exceeds
    the configured threshold. This is the new proactive discovery engine.
    """
    print("\n================================================================================\n[INFO] RUNNING KP-INDEX VIGILANCE CHECK...\n================================================================================")
    
    # 1. Load the Kp-index data
    if not os.path.exists(KP_INDEX_REPORT):
        print(f"[VIGILANCE] Kp-Index report '{KP_INDEX_REPORT}' not found. Skipping check.")
        return

    try:
        with open(KP_INDEX_REPORT, "r") as f:
            kp_data = json.load(f).get("daily_max_kp", {})
    except (json.JSONDecodeError, IOError) as e:
        print(f"[VIGILANCE ERROR] Could not read or parse Kp-Index report: {e}")
        return
        
    # 2. Get today's date and Kp value
    today_str = datetime.now().strftime('%Y-%m-%d')
    todays_kp = kp_data.get(today_str)
    
    if todays_kp is None:
        print(f"[VIGILANCE] No Kp-Index data found for today ({today_str}).")
        return

    # 3. Evaluate Trigger Condition
    print(f"[VIGILANCE] Today's maximum Kp-Index is {todays_kp}. Threshold is > {KP_TRIGGER_THRESHOLD}.")
    if int(todays_kp) > KP_TRIGGER_THRESHOLD:
        print(f"[!!! VIGILANCE TRIGGERED !!!] Kp-Index of {todays_kp} exceeds threshold. Initiating targeted search.")
        
        # 4. Generate and execute the dynamic search prompt
        try:
            template_path = os.path.join("prompts", "targeted_intersection_search.md")
            with open(template_path, "r") as f:
                template = f.read()

            prompt_content = template.format(
                location="Global",
                date_range_start=today_str,
                date_range_end=today_str,
                phenomenon_type="anomalous_technological_event, anomalous_electromagnetic_event"
            )

            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            prompt_filename = f"kp_vigilance_prompt_{timestamp}.md"
            prompt_filepath = os.path.join(GENERATED_PROMPTS_DIR, prompt_filename)
            
            os.makedirs(GENERATED_PROMPTS_DIR, exist_ok=True)
            with open(prompt_filepath, "w") as f:
                f.write(prompt_content)

            print(f"[VIGILANCE] Generated dynamic prompt: {prompt_filepath}")

            output_filename = f"kp_vigilance_report_{timestamp}.json"
            output_filepath = os.path.join(REPORTS_DIR, output_filename)
            
            # 5. Execute the search
            run_script("strategies/TargetedSearch.py", [
                "--prompt-file", prompt_filepath,
                "--output-file", output_filepath
            ])

        except Exception as e:
            print(f"[VIGILANCE ERROR] Failed to generate or run targeted search: {e}")
    else:
        print("[VIGILANCE] Kp-Index is within normal parameters. No action taken.")


def run_campaign_stage(stage):
    """Executes a single stage of a campaign."""
    print(
        f"\n================================================================================\n[INFO] STARTING: {stage['name']} (Mode: {stage['mode']})\n================================================================================"
    )

    tasks = stage.get("tasks", [])
    if not tasks:
        print(f"[WARNING] No tasks found in stage: {stage['name']}")
        return True

    # This function remains unchanged from the original supervisor.py
    if stage["mode"] == "parallel":
        processes = []
        for task in tasks:
            script_path = task["script"]
            args = task.get("args", [])
            if not os.path.dirname(script_path):
                if os.path.exists(os.path.join(STRATEGY_DIR, script_path)):
                    script_path = os.path.join(STRATEGY_DIR, script_path)
            command = [sys.executable, script_path] + args
            processes.append(
                subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                )
            )
        print(f"[INFO] --- Waiting for {len(processes)} parallel tasks to complete... ---")
        for p in processes:
            stdout, stderr = p.communicate()
            print(f"--- [COMPLETED PARALLEL TASK]: {os.path.basename(p.args[1])} ---")
            print(stdout)
            if stderr:
                print(f"--- STDERR ---\n{stderr}")
    elif stage["mode"] == "sequential":
        for task in tasks:
            script_path = task["script"]
            args = task.get("args", [])
            if not run_script(script_path, args):
                print(f"[CRITICAL] Halting campaign due to failure in stage: '{stage['name']}'")
                return False

    print(f"\n[INFO] COMPLETED: {stage['name']}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Aethelgard System Supervisor v2.0")
    parser.add_argument("campaign_file", help="Path to the initial campaign JSON file.")
    parser.add_argument(
        "--reflexive", action="store_true", help="Run a two-pass reflexive campaign."
    )
    args = parser.parse_args()

    os.makedirs(REPORTS_DIR, exist_ok=True)
    os.makedirs(CAMPAIGNS_DIR, exist_ok=True)

    # --- KEY MODIFICATION: Run Vigilance Check first ---
    run_kp_vigilance_check()

    # The rest of the main function remains the same
    try:
        with open(args.campaign_file, "r") as f:
            campaign = json.load(f)
        print(
            f"[INFO] Loaded campaign '{campaign['campaign_name']}' from '{args.campaign_file}'"
        )
    except Exception as e:
        print(f"[CRITICAL] Failed to load or parse campaign file: {e}")
        sys.exit(1)

    for stage in campaign["stages"]:
        if not run_campaign_stage(stage):
            sys.exit(1)

    if args.reflexive:
        print(
            "\n================================================================================\n[INFO] REFLEXIVE MODE: Starting Synthesis Phase...\n================================================================================"
        )
        if not run_script(SYNTHESIZER_SCRIPT):
            print("[CRITICAL] Halting reflexive campaign due to failure in Synthesis.")
            sys.exit(1)
        pass_2_campaign_file = os.path.join(CAMPAIGNS_DIR, "campaign_pass_2.json")
        if not os.path.exists(pass_2_campaign_file):
            print("[INFO] Synthesizer did not generate a second-pass campaign file. Ending.")
        else:
            with open(pass_2_campaign_file, "r") as f:
                pass_2_campaign = json.load(f)
            print(
                f"\n[INFO] REFLEXIVE MODE: Starting Targeted Phase using '{pass_2_campaign_file}'..."
            )
            for stage in pass_2_campaign["stages"]:
                if not run_campaign_stage(stage):
                    sys.exit(1)

    print(
        "\n================================================================================\n✅ AETHELGARD CAMPAIGN COMPLETED SUCCESSFULLY\n================================================================================"
    )


if __name__ == "__main__":
    main()