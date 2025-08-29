# File: intersection_analyzer.py
# CORRECTED AND STANDARDIZED VERSION v2.1

from datetime import datetime, timedelta, timezone
from itertools import combinations
import json
import logging
import math
import os
import sys
import time
from typing import Any, Dict, List, Optional
from rbi_calculator import RBICalculator

from geopy.distance import great_circle
from geopy.point import Point

# --- [Setup: Robust Pathing and Local Imports] ---
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

from chimera_core import ChimeraModels, ChimeraPrompts
# --- [End of Setup] ---

# --- Configuration ---
VECTOR_REPORT = "vector_report.json"
RESONANT_LOCATIONS_FILE = "resonant_locations_report.json"
OUTPUT_FILE = "intersection_analysis_report.json"
PROXIMITY_THRESHOLD_KM = 500
# *** FIX: Using the correct key from ResonanceScout ***
MIN_PSI_SCORE = 8.0

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class IntersectionAnalyzer:
    def __init__(self, models: ChimeraModels, prompts: ChimeraPrompts):
        self.models = models
        self.prompts = prompts
        self.location_cache: Dict[str, Optional[Point]] = {}
        self.vectors: List[Any] = []
        self.resonant_locations: List[Any] = []

    def load_data(self) -> bool:
        """Loads the required input files."""
        try:
            with open(VECTOR_REPORT, "r") as f:
                self.vectors = json.load(f).get("vectors", [])
            with open(RESONANT_LOCATIONS_FILE, "r") as f:
                locations_data = json.load(f).get("ranked_locations", [])

            # *** CRITICAL FIX: Filter using the correct key 'psi_total' ***
            self.resonant_locations = [
                loc
                for loc in locations_data
                if loc.get("psi_total", 0) >= MIN_PSI_SCORE
            ]
            
            logger.info(f"Loaded {len(self.vectors)} vectors.")
            logger.info(f"Loaded {len(locations_data)} total resonant locations, proceeding with {len(self.resonant_locations)} high-score locations (Ψ >= {MIN_PSI_SCORE}).")

            if not self.resonant_locations and locations_data:
                logger.warning("WARNING: No resonant locations met the minimum Ψ score threshold. No intersections will be found.")

            return True
        except FileNotFoundError as e:
            logger.error(
                f"Required input file not found: {e.filename}. Please run previous scripts first."
            )
            return False

    def get_lat_lon_for_location(self, location_name: str) -> Optional[Point]:
        """Converts a location name to a geopy Point, using a cache."""
        if location_name in self.location_cache:
            return self.location_cache[location_name]

        logger.info(f"Geocoding location: {location_name}...")
        prompt_template = self.prompts.get("get_coordinates.md")
        if not prompt_template:
            return None

        prompt = prompt_template.format(location_name=location_name)
        response = self.models.query_json_lite(prompt)
        time.sleep(1)

        if response and response.get("latitude") is not None:
            try:
                point = Point(
                    latitude=float(response["latitude"]),
                    longitude=float(response["longitude"]),
                )
                self.location_cache[location_name] = point
                return point
            except (ValueError, TypeError):
                logger.warning(
                    f"Geocoding returned invalid coordinates for: {location_name}"
                )

        logger.warning(f"Could not geocode location: {location_name}")
        self.location_cache[location_name] = None
        return None
    
        # --- RECOMMENDED PLACEMENT FOR THE NEW METHOD ---
    def is_terrestrial(self, location_str: str) -> bool:
        """
        Heuristic check to determine if a location is on Earth.
        Returns False if it looks like astronomical coordinates.
        """
        if not isinstance(location_str, str) or not location_str:
            return False # Handle potential non-string or empty data

        loc_lower = location_str.lower()
        # Keywords that indicate astronomical or non-terrestrial locations
        non_terrestrial_keys = ["ra", "dec", "extragalactic", "interstellar", "galaxy", "+", ":"]
        
        # Check if any of the keywords are present, or if the string starts with a digit
        if any(key in loc_lower for key in non_terrestrial_keys) or location_str.strip().startswith(('0','1','2','3','4','5','6','7','8','9')):
            return False
        
        return True
    # --- END OF RECOMMENDED PLACEMENT ---

    # *** CRITICAL FIX: Replaced the entire flawed function with a correct one ***
    def get_distance_to_great_circle_path(self, p_loc: Point, p1: Point, p2: Point) -> float:
        """
        Calculates the shortest distance from a point (p_loc) to the great-circle
        path defined by two other points (p1, p2).
        This uses the cross-track distance formula.
        """
        R = 6371  # Earth's radius in km

        # Angular distance from p1 to p_loc
        d13 = great_circle(p1, p_loc).kilometers / R
        # Initial bearing from p1 to p_loc
        brg13 = math.radians(self._calculate_bearing(p1, p_loc))
        # Initial bearing from p1 to p2 (the path)
        brg12 = math.radians(self._calculate_bearing(p1, p2))

        # Cross-track distance formula
        cross_track_distance = abs(math.asin(math.sin(d13) * math.sin(brg13 - brg12))) * R
        return cross_track_distance

    def _calculate_bearing(self, p1: Point, p2: Point) -> float:
        """Helper to calculate initial bearing between two points."""
        lat1, lon1 = math.radians(p1.latitude), math.radians(p1.longitude)
        lat2, lon2 = math.radians(p2.latitude), math.radians(p2.longitude)

        dLon = lon2 - lon1
        y = math.sin(dLon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dLon)
        
        bearing = math.atan2(y, x)
        return (math.degrees(bearing) + 360) % 360
    
    def _get_projected_point_on_path(self, p_loc: Point, p1: Point, p2: Point) -> Point:
        """
        Calculates the point on the great-circle path (p1 to p2) that is
        closest to the given location (p_loc).
        """
        R = 6371  # Earth's radius in km

        d13 = great_circle(p1, p_loc).kilometers / R
        brg13 = math.radians(self._calculate_bearing(p1, p_loc))
        brg12 = math.radians(self._calculate_bearing(p1, p2))

        # Along-track distance from p1 to the projected point
        d_xt = math.acos(math.cos(d13) / math.cos(math.asin(math.sin(d13) * math.sin(brg13 - brg12))))
        
        # Calculate the coordinates of this projected point
        lat1, lon1 = math.radians(p1.latitude), math.radians(p1.longitude)
        
        lat_proj = math.asin(math.sin(lat1) * math.cos(d_xt) + math.cos(lat1) * math.sin(d_xt) * math.cos(brg12))
        dlon_proj = math.atan2(math.sin(brg12) * math.sin(d_xt) * math.cos(lat1), math.cos(d_xt) - math.sin(lat1) * math.sin(lat_proj))
        lon_proj = lon1 + dlon_proj

        return Point(latitude=math.degrees(lat_proj), longitude=math.degrees(lon_proj))

    def _calculate_intersection_time(self, p1: Point, p2: Point, p_proj: Point, d1: datetime, d2: datetime) -> datetime:
        """
        Calculates the interpolated time at the projected point (p_proj)
        along the spatio-temporal vector from (p1, d1) to (p2, d2).
        """
        total_dist = great_circle(p1, p2).kilometers
        dist_to_proj = great_circle(p1, p_proj).kilometers
        
        # Clamp the distance to ensure it's within the segment bounds
        if dist_to_proj > total_dist:
             dist_to_proj = total_dist
        if not math.isclose(great_circle(p_proj, p2).kilometers, total_dist - dist_to_proj, abs_tol=1e-1):
             dist_to_proj = total_dist - great_circle(p_proj, p2).kilometers

        time_fraction = dist_to_proj / total_dist if total_dist > 0 else 0.5
        
        # Ensure the fraction is between 0 and 1
        time_fraction = max(0.0, min(1.0, time_fraction))
        
        total_timedelta = d2 - d1
        intersection_date = d1 + total_timedelta * time_fraction
        
        return intersection_date

    def is_terrestrial(self, location_str: str) -> bool:
        """Heuristic check to determine if a location is on Earth."""
        loc_lower = location_str.lower()
        non_terrestrial_keys = ["ra ", "dec ", "extragalactic", "interstellar", "galaxy"]
        return not any(key in loc_lower for key in non_terrestrial_keys)

    def analyze(self):
        """Main analysis loop to find and investigate intersections."""
        if not self.load_data() or not self.vectors or not self.resonant_locations:
            logger.error("Aborting analysis due to missing data.")
            return

        hits = []
        for i, vector in enumerate(self.vectors):
            logger.info(f"Analyzing Vector {i+1}/{len(self.vectors)}...")

            loc1_str = vector[0].get("location", "")
            loc2_str = vector[1].get("location", "")

            if not (self.is_terrestrial(loc1_str) and self.is_terrestrial(loc2_str)):
                logger.info(f"-> Skipping non-terrestrial vector: {vector[0]['description']}")
                continue

            p1 = self.get_lat_lon_for_location(loc1_str)
            p2 = self.get_lat_lon_for_location(loc2_str)

            if not p1 or not p2:
                logger.warning(f"-> Skipping vector due to geocoding failure for endpoints: {loc1_str} or {loc2_str}")
                continue

            for loc in self.resonant_locations:
                p_loc = self.get_lat_lon_for_location(loc["location_name"])
                if not p_loc:
                    continue

                # *** CRITICAL FIX: Using the new, correct distance calculation ***
                proximity = self.get_distance_to_great_circle_path(p_loc, p1, p2)

                if proximity <= PROXIMITY_THRESHOLD_KM:
                    logger.info(
                        f"[!!! HIT !!!] Vector '{vector[0]['description']}' -> '{vector[1]['description']}' passes {proximity:.2f} km from resonant location '{loc['location_name']}'."
                    )
                    
                    # --- New, Corrected Temporal Calculation ---
                    d1 = datetime.fromisoformat(vector[0]["date"].replace('Z', '+00:00'))
                    d2 = datetime.fromisoformat(vector[1]["date"].replace('Z', '+00:00'))
                    
                    # 1. Find the actual point of closest approach on the vector's path
                    projected_point = self._get_projected_point_on_path(p_loc, p1, p2)
                    
                    # 2. Calculate the interpolated time at that projected point
                    intersection_date = self._calculate_intersection_time(p1, p2, projected_point, d1, d2)
                    
                    hit_data = {
                        "resonant_location": loc,
                        "intersecting_vector": vector,
                        "intersection_proximity_km": round(proximity, 2),
                        "intersection_date_utc": intersection_date.isoformat(),
                    }
                    hits.append(hit_data)

        self.save_report(hits)

    def save_report(self, hits: List[Dict[str, Any]]):
        """Saves the final analysis report."""
        report = {
            # --- FIX: Replace the broken function call with the correct one ---
            "report_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "strategy_used": "Intersection_Analyzer_v2.1_CorrectedPath",
            "intersections_found": len(hits),
            "analysis": hits,
        }
        with open(OUTPUT_FILE, "w") as f:
            json.dump(report, f, indent=4)
        logger.info(f"Intersection analysis complete. Report saved to '{OUTPUT_FILE}'.")

if __name__ == "__main__":
    print("================================================================")
    print("Initializing Intersection Analyzer (v2.1 - Corrected Pathing)...")
    print("================================================================")

    try:
        models = ChimeraModels(config_path="config.json")
        prompts = ChimeraPrompts(prompt_dir="prompts")
    except Exception as e:
        logger.critical(f"Failed to initialize core modules: {e}")
        sys.exit(1)

    analyzer = IntersectionAnalyzer(models, prompts)
    analyzer.analyze()

    print("\n================================================================")
    print(" Intersection Analysis completed successfully.")
    print("================================================================")