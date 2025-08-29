# File: strategies/TargetedSearch.py

import argparse
import json
import os
import sys

import google.generativeai as genai

# --- Robust Pathing Configuration ---
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")

# --- Core Logic ---


def load_api_key_from_config():
    if not os.path.exists(CONFIG_FILE):
        print(f"[FATAL ERROR] Configuration file not found: '{CONFIG_FILE}'")
        return None
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f).get("api_key")
    except Exception as e:
        print(f"[FATAL ERROR] Could not read config file: {e}")
        return None


def configure_gemini(api_key):
    genai.configure(api_key=api_key)
    print("[SUCCESS] Gemini API configured successfully.")


def load_prompt_from_file(prompt_path):
    # This path is now absolute or relative to the project root
    try:
        with open(prompt_path, "r") as f:
            return f.read()
    except FileNotFoundError:
        print(f"[FATAL ERROR] Dynamic prompt file not found: {prompt_path}")
        return None


def query_gemini_json(prompt):
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        generation_config=genai.types.GenerationConfig(
            response_mime_type="application/json"
        ),
    )
    try:
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        print(f"[FAILURE] Could not get a valid JSON response. Error: {e}")
    return None


def run():
    parser = argparse.ArgumentParser(
        description="A generic strategy to run a targeted search from a dynamic prompt file."
    )
    parser.add_argument(
        "--prompt-file",
        required=True,
        help="Path to the dynamically generated prompt file.",
    )
    parser.add_argument(
        "--output-file", required=True, help="Path to save the output JSON report."
    )
    args = parser.parse_args()

    # Make file paths absolute to avoid issues with current working directory
    prompt_path_abs = os.path.join(PROJECT_ROOT, args.prompt_file)
    output_path_abs = os.path.join(PROJECT_ROOT, args.output_file)

    print(
        f"--- [STRATEGY: TARGETED_SEARCH on {os.path.basename(args.prompt_file)}] ---"
    )

    api_key = load_api_key_from_config()
    if not api_key:
        sys.exit(1)
    configure_gemini(api_key)

    prompt = load_prompt_from_file(prompt_path_abs)
    if not prompt:
        sys.exit(1)

    print(" -> Executing targeted deep-search...")
    response_data = query_gemini_json(prompt)

    if response_data:
        try:
            with open(output_path_abs, "w") as f:
                json.dump(response_data, f, indent=4)
            print(f"[SUCCESS] Targeted search results saved to '{output_path_abs}'")
        except Exception as e:
            print(f"[FAILURE] Could not write output file: {e}")
    else:
        print("[FAILURE] Did not receive valid data from the model.")

    print("\n--- [STRATEGY COMPLETE] ---")


if __name__ == "__main__":
    run()
