# File: CorrelationAnalyzer.py

import json
import logging
import os
import sys
from datetime import datetime, timezone
import pandas as pd
from scipy.stats import chi2_contingency
import numpy as np

# --- [Universal Path & Import Setup] ---
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
# --- [End of Setup] ---

# --- Configuration ---
ANOMALY_MASTER_FILE = "analysis_results_master.json"
KP_INDEX_FILE = "report_kp_index.json"
OUTPUT_FILE = "correlation_analysis_report.json"

# We define Kp bins to group the data. >= 5 is considered an active or storm level.
KP_BINS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
STORM_THRESHOLD = 5

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class CorrelationAnalyzer:
    def __init__(self):
        self.anomalies = []
        self.kp_data = {}

    def load_data(self) -> bool:
        """Loads the master anomaly report and the Kp-index history."""
        logger.info("Loading master data files...")
        try:
            with open(ANOMALY_MASTER_FILE, "r", encoding="utf-8") as f:
                # The aggregator saves the list under the "events" key
                self.anomalies = json.load(f).get("events", [])
            
            with open(KP_INDEX_FILE, "r", encoding="utf-8") as f:
                # The scout saves the dictionary under the "daily_max_kp" key
                self.kp_data = json.load(f).get("daily_max_kp", {})
            
            if not self.anomalies or not self.kp_data:
                logger.error("One or both data files are empty or missing the required keys.")
                return False

            logger.info(f"Loaded {len(self.anomalies)} anomalies and {len(self.kp_data)} days of Kp data.")
            return True
        except FileNotFoundError as e:
            logger.error(f"Required data file not found: {e.filename}")
            return False
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON in a data file: {e}")
            return False

    def perform_correlation(self) -> dict:
        """
        The core analysis function. Correlates anomalies with Kp-index values
        and performs a Chi-squared test for statistical significance.
        """
        logger.info("Beginning correlation analysis...")
        
        # --- 1. Bin the Kp data to find the background distribution ---
        kp_series = pd.Series(self.kp_data)
        # Count how many days fall into each Kp-index level
        background_kp_counts = kp_series.value_counts().sort_index()
        total_days = len(self.kp_data)
        
        # --- 2. Correlate each anomaly with the Kp-index for its date ---
        anomaly_kp_values = []
        for anomaly in self.anomalies:
            # Dates are in 'YYYY-MM-DD' format from the scout reports
            event_date = anomaly.get("date", "").split("T")[0]
            if event_date in self.kp_data:
                anomaly_kp_values.append(self.kp_data[event_date])
        
        if not anomaly_kp_values:
            logger.error("No anomalies could be matched to a Kp-index date. Check date formats.")
            return {}
            
        # Count how many anomalies occurred at each Kp-index level
        anomaly_kp_counts = pd.Series(anomaly_kp_values).value_counts().sort_index()
        
        # --- 3. Perform the Chi-squared test for statistical significance ---
        # We are comparing the distribution of Kp values on anomaly days
        # to the background distribution of Kp values on all days.
        
        # Create a contingency table
        contingency_table = pd.DataFrame({
            'anomaly_days': anomaly_kp_counts,
            'non_anomaly_days': background_kp_counts - anomaly_kp_counts
        }).fillna(0).astype(int)
        
        # Add a small value to avoid division by zero if a bin is empty
        contingency_table = contingency_table + 1
        
        chi2, p_value, _, _ = chi2_contingency(contingency_table)
        
        # --- 4. Prepare the final report data ---
        # Convert pandas Series to dict for JSON serialization
        observed_dist = {str(k): int(v) for k, v in anomaly_kp_counts.items()}
        expected_dist_pct = {str(k): float(v / total_days) for k, v in background_kp_counts.items()}
        
        # Interpret the p-value
        significance_conclusion = "The correlation is NOT statistically significant (p >= 0.05)."
        if p_value < 0.05:
            significance_conclusion = "The correlation IS statistically significant (p < 0.05)."
        if p_value < 0.01:
            significance_conclusion = "The correlation is HIGHLY statistically significant (p < 0.01)."

        analysis_summary = {
            "total_anomalies_analyzed": len(self.anomalies),
            "anomalies_with_kp_data": len(anomaly_kp_values),
            "chi_squared_statistic": chi2,
            "p_value": p_value,
            "significance_conclusion": significance_conclusion,
            "observed_anomaly_distribution": observed_dist,
            "expected_background_distribution_percent": expected_dist_pct,
            "hypothesis_evaluation": (
                f"Based on a p-value of {p_value:.6f}, Dr. Chen's hypothesis that anomalous events "
                f"cluster around periods of high geomagnetic disturbance is {'supported' if p_value < 0.05 else 'not supported'} "
                "by this analysis."
            )
        }
        
        logger.info(f"Analysis complete. p-value: {p_value:.6f}. Conclusion: {significance_conclusion}")
        return analysis_summary

    def save_report(self, analysis_data: dict):
        """Saves the final analysis report."""
        if not analysis_data:
            logger.error("Analysis produced no data. Report will not be saved.")
            return

        output_data = {
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "CorrelationAnalyzer_v1",
            "analysis_summary": analysis_data
        }
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Correlation analysis report saved to '{OUTPUT_FILE}'")

if __name__ == "__main__":
    print("================================================================")
    print("Initializing Correlation Analyzer...")
    print("================================================================")
    
    analyzer = CorrelationAnalyzer()
    if analyzer.load_data():
        final_analysis = analyzer.perform_correlation()
        analyzer.save_report(final_analysis)
    else:
        logger.critical("Could not load necessary data. Halting analysis.")

    print("\n================================================================")
    print("[SUCCESS] Correlation Analyzer completed.")
    print("================================================================")