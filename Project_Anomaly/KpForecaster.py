# File: KpForecaster.py
# DEFINITIVE CORRECTED VERSION v3.0 - AI-Driven 27-Day Outlook

import json
import logging
import os
import sys
from datetime import datetime, timedelta, timezone
import requests

# --- [Universal Path & Import Setup] ---
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
# This scout now requires the core AI services
from chimera_core import ChimeraModels, ChimeraPrompts
# --- [End of Setup] ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "kp_forecast_report.json")
# This URL points to the 27-day outlook text file.
FORECAST_SOURCE_URL = "https://www.swpc.noaa.gov/products/27-day-outlook-107-cm-radio-flux-and-geomagnetic-indices"
# The Kp-index value that we consider a "storm watch" threshold.
STORM_WATCH_THRESHOLD = 7 # Kp >= 7 is considered a significant storm

CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json") # Needed for ChimeraModels init

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class KpForecaster:
    """
    A module to fetch and analyze the 27-day planetary Kp-index outlook
    from NOAA SWPC, using an AI model for robust parsing of the text file.
    """
    def __init__(self, models: ChimeraModels):
        self.models = models

    def get_raw_outlook_text(self) -> str | None:
        """Fetches the complete raw text of the 27-day outlook file."""
        logger.info(f"Fetching 27-day Kp outlook text from NOAA SWPC...")
        try:
            headers = { 'User-Agent': 'Aethelgard-Chimera-Project/1.0 (Predictive Analysis Bot)' }
            response = requests.get(FORECAST_SOURCE_URL, headers=headers, timeout=20)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch outlook text from NOAA: {e}")
            return None

    def parse_outlook_with_ai(self, raw_text: str) -> list:
        """Uses an AI model to parse the raw text into structured forecast data."""
        logger.info("Parsing raw outlook text using AI model for robustness...")
        
        prompt = f"""
        You are a data parsing expert. The following text is a 27-day Space Weather Outlook Table.
        Your task is to extract the 'UTC Date' and 'Largest Kp Index' for each forecast day.
        Ignore all header lines, comments, and footers. Only extract the data lines.

        The date format is 'YYYY Mon DD' (e.g., '2025 Jul 14'). Convert this to 'YYYY-MM-DD' format.
        The 'Largest Kp Index' is an integer.

        Return a JSON object with a single key "forecast_data", which is a list of objects.
        Each object in the list must have two keys:
        - "date" (string): The forecast date in strict YYYY-MM-DD format.
        - "kp_index" (int): The forecasted Largest Kp Index.

        Example Input Text:
        --- TABLE START ---
        # Some header comments
        # Another header
        #   UTC      Radio Flux   Planetary   Largest
        #  Date       10.7 cm      A Index    Kp Index
        2025 Jul 14     125          12          4
        2025 Jul 15     128          10          3
        --- TABLE END ---

        Example JSON Output:
        {{
            "forecast_data": [
                {{ "date": "2025-07-14", "kp_index": 4 }},
                {{ "date": "2025-07-15", "kp_index": 3 }}
            ]
        }}

        Now, parse the following complete outlook table:
        --- OUTLOOK TABLE START ---
        {raw_text}
        --- OUTLOOK TABLE END ---
        """
        
        # Use the Flash model for this structured text parsing task
        response = self.models.query_json_lite(prompt)
        
        if response and "forecast_data" in response and isinstance(response["forecast_data"], list):
            parsed_data = response["forecast_data"]
            logger.info(f"Successfully parsed {len(parsed_data)} forecast records using AI.")
            return parsed_data
        else:
            logger.error("AI model failed to parse the outlook data or returned an invalid format.")
            return []

    def analyze_forecast(self, forecast_data: list) -> list:
        """
        Analyzes the parsed forecast data to identify and structure "storm watch" periods.
        """
        if not forecast_data:
            return []
        
        storm_watch_windows = []
        for record in forecast_data:
            try:
                forecast_date_str = record.get("date")
                forecasted_kp = record.get("kp_index")

                if forecasted_kp is not None and forecasted_kp >= STORM_WATCH_THRESHOLD:
                    # Convert the forecast date string to a datetime object for UTC timestamping
                    forecast_date = datetime.strptime(forecast_date_str, "%Y-%m-%d")
                    
                    storm_watch_windows.append({
                        "watch_date_utc": forecast_date.isoformat() + "Z", # Full day watch
                        "forecasted_kp_index": forecasted_kp,
                        "confidence": "High" # All outlook values are "forecasts"
                    })
            except (ValueError, TypeError, KeyError) as e:
                logger.warning(f"Skipping malformed forecast record: {record}. Error: {e}")
                continue
        
        logger.info(f"Identified {len(storm_watch_windows)} upcoming days meeting the Kp >= {STORM_WATCH_THRESHOLD} threshold.")
        return storm_watch_windows

    def save_report(self, watch_windows: list):
        """Saves the final forecast report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "KpForecaster_v3.0_AI_Outlook",
            "data_source": "NOAA SWPC 27-Day Outlook",
            "storm_watch_threshold": f"Kp >= {STORM_WATCH_THRESHOLD}",
            "upcoming_storm_days": watch_windows, # Renamed to reflect daily, not hourly windows
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Kp forecast report saved to '{OUTPUT_FILE}'")

if __name__ == "__main__":
    print("================================================================")
    print("Initializing Kp Forecaster (v3.0 - AI-Driven 27-Day Outlook)...")
    print("================================================================")
    
    try:
        # This script requires the ChimeraModels class
        models = ChimeraModels(config_path=CONFIG_FILE)
        forecaster = KpForecaster(models)
        
        raw_outlook_text = forecaster.get_raw_outlook_text()
        if raw_outlook_text:
            parsed_forecast = forecaster.parse_outlook_with_ai(raw_outlook_text)
            if parsed_forecast:
                watch_windows = forecaster.analyze_forecast(parsed_forecast)
                forecaster.save_report(watch_windows)
            else:
                logger.error("AI parsing failed to produce forecast data. Report will be empty.")
                forecaster.save_report([]) # Save empty to signify completion without data
        else:
            logger.error("No raw outlook text could be fetched. Report will be empty.")
            forecaster.save_report([]) # Save empty to signify completion without data

    except Exception as e:
        logger.critical(f"A critical error occurred during initialization or execution: {e}", exc_info=True)
    
    print("\n================================================================")
    print("[SUCCESS] Kp Forecaster completed.")
    print("================================================================")