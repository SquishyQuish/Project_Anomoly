# File: strategies/KpIndexScout.py
# DEFINITIVE CORRECTED VERSION v8.0 - Blueprint Accurate

import json
import logging
import os
import sys
from datetime import datetime, timezone
import pandas as pd
import urllib.request
import urllib.error

# --- [Universal Path & Import Setup] ---
STRATEGY_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(STRATEGY_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
# --- [End of Setup] ---

# --- Configuration ---
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "report_kp_index.json")
BASE_URL = "https://kp.gfz-potsdam.de/app/json/"

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class KpIndexScout:
    """
    A non-AI scout to fetch historical planetary Kp-index data from the
    authoritative source (GFZ Potsdam), built according to their official
    Python blueprint.
    """
    def get_kp_data_for_range(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetches Kp-index data for a given date range from the GFZ JSON API."""
        logger.info(f"Fetching Kp-index data from {start_date} to {end_date}...")
        
        try:
            # Construct the URL exactly as specified in the official documentation
            time_string = f"start={start_date}&end={end_date}"
            # CRITICAL FIX: Add the missing &index=Kp parameter
            url = f"{BASE_URL}?{time_string}&index=Kp&status=def"

            # Use the same libraries as the official code for maximum compatibility
            with urllib.request.urlopen(url) as webURL:
                binary = webURL.read()
                text = binary.decode('utf-8')

            data = json.loads(text)
            
            if not data.get('datetime') or not data.get('Kp'):
                logger.error("API response is missing expected 'datetime' or 'Kp' keys.")
                return pd.DataFrame()

            df = pd.DataFrame({
                'datetime_utc': pd.to_datetime(data['datetime']),
                'kp_index': pd.to_numeric(data['Kp'], errors='coerce')
            })
            df.dropna(inplace=True)
            return df

        except urllib.error.URLError as e:
            logger.error(f"Failed to fetch data from GFZ API: {e}. URL: {url}")
            return pd.DataFrame()
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse API response from GFZ: {e}")
            return pd.DataFrame()

    def aggregate_daily_max(self, df: pd.DataFrame) -> dict:
        """Aggregates the 3-hourly Kp data into a daily maximum Kp value."""
        if df.empty: return {}
        df = df.set_index('datetime_utc')
        daily_max_kp = df.resample('D')['kp_index'].max()
        daily_max_kp.dropna(inplace=True)
        return {date.strftime('%Y-%m-%d'): int(value) for date, value in daily_max_kp.items()}

    def save_report(self, daily_data: dict):
        """Saves the final report."""
        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "KpIndexScout_v8.0_Blueprint_Accurate",
            "data_source": "GFZ German Research Centre for Geosciences, Potsdam",
            "description": "A daily mapping of date to the maximum planetary Kp-index for that day.",
            "daily_max_kp": daily_data,
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Kp-index report saved to '{OUTPUT_FILE}'")

    def run_full_campaign(self, start_year: int, end_year: int):
        """
        Runs the full data gathering campaign, fetching data in 2-year chunks.
        """
        all_data_df = pd.DataFrame()
        for year in range(start_year, end_year + 1, 2):
            start_str = f"{year}-01-01T00:00:00Z"
            current_end_year = min(year + 1, end_year)
            end_str = f"{current_end_year}-12-31T23:59:59Z"

            chunk_df = self.get_kp_data_for_range(start_str, end_str)
            if not chunk_df.empty:
                all_data_df = pd.concat([all_data_df, chunk_df], ignore_index=True)
        
        if not all_data_df.empty:
            logger.info(f"Successfully fetched a total of {len(all_data_df)} 3-hourly records from GFZ.")
            daily_max_data = self.aggregate_daily_max(all_data_df)
            logger.info(f"Aggregated data into {len(daily_max_data)} daily maximums.")
            self.save_report(daily_max_data)
        else:
            logger.error("No data could be fetched for the entire campaign. Aborting.")


if __name__ == "__main__":
    print("================================================================")
    print("Initializing Kp-Index Scout Strategy (v8.0 - Blueprint Accurate)...")
    print("================================================================")
    
    scout = KpIndexScout()
    scout.run_full_campaign(start_year=1980, end_year=datetime.now().year - 1)
    
    print("\n================================================================")
    print("[SUCCESS] Kp-Index Scout Strategy completed.")
    print("================================================================")