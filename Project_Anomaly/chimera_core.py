# File: chimera_core.py
# DEFINITIVE CORRECTED VERSION v3.1 - EXPLICIT IS BETTER

import json
import logging
import os
import re
import time
from datetime import datetime, timedelta, timezone
from itertools import combinations
from typing import Any, Dict, Optional

import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from pydantic import BaseModel, Field

# --- Basic Logging Setup ---
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# --- Universal Helper Functions (Unchanged) ---
def get_utc_timestamp() -> str:
    """Returns a timezone-aware, ISO-formatted timestamp in UTC."""
    return datetime.now(timezone.utc).isoformat()

def sanitize_and_repair_json(dirty_json_string: str) -> Optional[str]:
    """
    Attempts to repair a potentially truncated or malformed JSON string.
    This is a robust function to handle API inconsistencies.
    """
    if not isinstance(dirty_json_string, str):
        return None
    # 1. Remove leading/trailing whitespace and code block markers
    text = dirty_json_string.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()
    if not text:
        return None
    # 2. Find the last valid bracket or brace to handle truncation
    last_brace = text.rfind('}')
    last_bracket = text.rfind(']')
    if last_brace == -1 and last_bracket == -1:
        return text # Return as-is if no closing characters found
    last_valid_char_pos = max(last_brace, last_bracket)
    text = text[:last_valid_char_pos + 1]
    # 3. Balance the brackets and braces
    open_braces = text.count('{')
    close_braces = text.count('}')
    open_brackets = text.count('[')
    close_brackets = text.count(']')
    text += '}' * (open_braces - close_braces)
    text += ']' * (open_brackets - close_brackets)
    # 4. Remove trailing commas that break parsers
    text = re.sub(r',\s*([}\]])', r'\1', text)
    return text

# --- Main Service Classes ---

class ChimeraConfig(BaseModel):
    """Pydantic model for robust configuration loading."""
    api_key: str = Field(..., min_length=10)

class ChimeraModels:
    """A centralized class for handling all Gemini API interactions."""

    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        if self.config:
            genai.configure(api_key=self.config.api_key)
            logger.info("Gemini API configured successfully.")
        else:
            raise ValueError("Failed to configure Gemini API. Check config.json.")

        # --- Explicit, Three-Tiered Model Definitions ---
        self.pro_model_name = "gemini-2.5-flash"
        self.flash_model_name = "gemini-2.5-flash"
        self.lite_model_name = "gemini-2.5-flash-lite-preview-06-17"
        self.grounded_model_name = "gemini-2.5-flash"

    def _load_config(self, config_path: str) -> Optional[ChimeraConfig]:
        """Loads and validates the API key from the config file."""
        if not os.path.exists(config_path):
            logger.critical(f"FATAL ERROR: Configuration file not found: '{config_path}'")
            return None
        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)
            config = ChimeraConfig(**config_data)
            if "YOUR_API_KEY_HERE" in config.api_key:
                logger.critical(f"FATAL ERROR: API key is a placeholder in '{config_path}'.")
                return None
            return config
        except Exception as e:
            logger.critical(f"FATAL ERROR: Invalid config file '{config_path}': {e}")
            return None

    def _query_model(self, model_name: str, prompt: str, retries: int, delay: int, generation_config: Optional[GenerationConfig] = None) -> Optional[genai.types.GenerateContentResponse]:
        """A private, robust method for all model API calls with retry logic."""
        model = genai.GenerativeModel(model_name)
        for attempt in range(retries):
            try:
                response = model.generate_content(prompt, generation_config=generation_config)
                if response.candidates and response.candidates[0].finish_reason.name != "STOP":
                    logger.warning(f"API call finished with reason: {response.candidates.finish_reason.name}. Response may be incomplete.")
                return response
            except Exception as e:
                if attempt < retries - 1:
                    logger.warning(f"API call failed: {e}. Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    logger.error(f"Could not get a valid response after {retries} attempts for prompt: {prompt[:100]}...")
                    return None
        return None

    def _process_json_response(self, response: Optional[genai.types.GenerateContentResponse], prompt: str) -> Optional[Dict[str, Any]]:
        """A private helper to sanitize and parse a JSON response from any model."""
        if not (response and response.text):
            logger.warning(f"Query for prompt '{prompt[:50]}...' returned no response or empty text.")
            return None
        repaired_text = sanitize_and_repair_json(response.text)
        if not repaired_text:
            logger.error(f"JSON Sanitizer failed to process the response text: {response.text}")
            return None
        try:
            return json.loads(repaired_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON even after repair. Error: {e}.")
            logger.error(f"Original Text: {response.text}")
            logger.error(f"Repaired Text: {repaired_text}")
            return None

    # --- New, Explicit Public Query Functions ---

    def query_json_flash(self, prompt: str, retries: int = 3, delay: int = 5) -> Optional[Dict[str, Any]]:
        """Sends a query to the FLASH model. The new default for most scouting."""
        logger.info(f" -> [FLASH QUERY] Executing...")
        # --- FIX: Re-added GenerationConfig with token limits ---
        json_config = GenerationConfig(
            response_mime_type="application/json",
            max_output_tokens=16000  # A safe, reasonable limit for Flash
        )
        response = self._query_model(self.flash_model_name, prompt, retries, delay, json_config)
        return self._process_json_response(response, prompt)

    def query_json_pro(self, prompt: str, retries: int = 3, delay: int = 5) -> Optional[Dict[str, Any]]:
        """Sends a query to the PRO model for critical reasoning tasks."""
        logger.info(f" -> [PRO QUERY] Executing for deep analysis...")
        # --- FIX: Re-added GenerationConfig with token limits ---
        json_config = GenerationConfig(
            response_mime_type="application/json",
            max_output_tokens=16000  # Pro can handle much more, but 8k is a safe default
        )
        response = self._query_model(self.pro_model_name, prompt, retries, delay, json_config)
        return self._process_json_response(response, prompt)

    def query_json_lite(self, prompt: str, retries: int = 3, delay: int = 5) -> Optional[Dict[str, Any]]:
        """Sends a query to the LITE model for high-volume utility tasks."""
        logger.info(f" -> [LITE QUERY] Executing...")
        # --- FIX: Re-added GenerationConfig with token limits ---
        json_config = GenerationConfig(
            response_mime_type="application/json",
            max_output_tokens=16000  # Lite models typically have smaller limits
        )
        response = self._query_model(self.lite_model_name, prompt, retries, delay, json_config)
        return self._process_json_response(response, prompt)
    
    def query_grounded_tool(self, query: str, retries: int = 3, delay: int = 10) -> Optional[str]:
        """Executes a grounded search using the Flash model."""
        logger.info(f"-> [GROUNDED QUERY] Executing search: '{query}'")
        search_prompt = f"Please search for and provide a detailed summary of information about: {query}"
        response = self._query_model(self.grounded_model_name, search_prompt, retries, delay)
        if response and response.text:
            logger.info("-> [GROUNDED QUERY] Received search results.")
            return response.text
        logger.warning("-> [GROUNDED QUERY] Failed to get search results.")
        return None

class ChimeraPrompts:
    """A simple, robust class for loading prompt templates from a directory."""
    def __init__(self, prompt_dir: str = "prompts"):
        self.prompt_dir = os.path.abspath(prompt_dir)
    def get(self, filename: str) -> Optional[str]:
        """Loads a prompt file by its name."""
        filepath = os.path.join(self.prompt_dir, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Prompt file not found: {filepath}")
            return None