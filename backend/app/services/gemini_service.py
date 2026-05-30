"""
Gemini AI Service
==================
Wrapper around Google's Generative AI SDK for structured text generation.
Handles prompt submission, JSON extraction, error handling, and retries.
"""

import os
import re
import json
import time
import logging
from typing import Optional

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("webpulse.gemini")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
genai.configure(api_key=GEMINI_API_KEY)

# Use Gemini 2.5 Flash for fast, cost-effective generation
model = genai.GenerativeModel("gemini-2.5-flash")


class GeminiService:
    """
    Service layer for Gemini AI interactions.
    
    Provides methods for text generation and structured JSON generation
    with retry logic and error handling.
    """

    def __init__(self):
        self.model = model
        self.max_retries = 3
        self.retry_delay = 2  # seconds

    def generate_response(self, prompt: str) -> str:
        """
        Generate a plain text response from Gemini.
        
        Args:
            prompt: The prompt to send to the model.
            
        Returns:
            Generated text response.
            
        Raises:
            RuntimeError: If all retry attempts fail.
        """
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info("Gemini request (attempt %d/%d) — prompt length: %d chars",
                           attempt, self.max_retries, len(prompt))
                
                response = self.model.generate_content(prompt)
                
                if response and response.text:
                    logger.info("Gemini response received — %d chars", len(response.text))
                    return response.text
                else:
                    logger.warning("Gemini returned empty response on attempt %d", attempt)

            except Exception as e:
                logger.error("Gemini error on attempt %d: %s", attempt, str(e))
                if attempt < self.max_retries:
                    wait = self.retry_delay * attempt
                    logger.info("Retrying in %d seconds...", wait)
                    time.sleep(wait)

        raise RuntimeError("Gemini API failed after all retry attempts")

    def generate_json_response(self, prompt: str) -> dict:
        """
        Generate a structured JSON response from Gemini.
        
        Appends a JSON instruction to the prompt, calls the model,
        and extracts valid JSON from the response (which may be
        wrapped in markdown code blocks).
        
        Args:
            prompt: The prompt to send (should describe desired JSON structure).
            
        Returns:
            Parsed JSON dict.
        """
        # Append JSON instruction
        json_prompt = (
            f"{prompt}\n\n"
            "IMPORTANT: Respond ONLY with valid JSON. "
            "Do not include any text before or after the JSON. "
            "Do not wrap the JSON in markdown code blocks. "
            "Ensure all strings are properly escaped."
        )

        raw_response = self.generate_response(json_prompt)
        return self._extract_json(raw_response)

    def _extract_json(self, text: str) -> dict:
        """
        Extract JSON from a Gemini response that may contain markdown formatting.
        
        Tries multiple strategies:
        1. Direct JSON parse
        2. Extract from ```json ... ``` blocks
        3. Find first { ... } or [ ... ] substring
        
        Args:
            text: Raw response text from Gemini.
            
        Returns:
            Parsed dict or empty dict on failure.
        """
        text = text.strip()

        # Strategy 1: Direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Strategy 2: Extract from markdown code blocks
        code_block_pattern = r"```(?:json)?\s*\n?(.*?)\n?```"
        matches = re.findall(code_block_pattern, text, re.DOTALL)
        for match in matches:
            try:
                return json.loads(match.strip())
            except json.JSONDecodeError:
                continue

        # Strategy 3: Find the first complete JSON object
        # Look for outermost { ... }
        brace_start = text.find("{")
        if brace_start != -1:
            depth = 0
            for i in range(brace_start, len(text)):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                if depth == 0:
                    candidate = text[brace_start:i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break

        # Strategy 4: Look for outermost [ ... ] (array)
        bracket_start = text.find("[")
        if bracket_start != -1:
            depth = 0
            for i in range(bracket_start, len(text)):
                if text[i] == "[":
                    depth += 1
                elif text[i] == "]":
                    depth -= 1
                if depth == 0:
                    candidate = text[bracket_start:i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break

        # All strategies failed — return raw text in a wrapper
        logger.warning("Could not extract JSON from Gemini response, returning raw text")
        return {"raw_response": text}


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
gemini_service = GeminiService()