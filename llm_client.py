"""Reliable LLM client with offline mock and optional live mode."""

import os
import time
import mock_llm

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL_NAME = "openai/gpt-4o-mini"

LLM_STATS = {
    "total_requests": 0,
    "successful_requests": 0,
    "rate_limits": 0,
    "recovered_rate_limits": 0,
    "length_responses": 0
}


# Reset independent experiments

def reset_llm_stats():

    mock_llm.reset()

    for key in LLM_STATS:
        LLM_STATS[key] = 0


# ==========================================
# Task 1: Reliable LLM Client
# ==========================================

def call_llm(
    messages,
    max_tokens=300,
    temperature=0.0,
    url=API_URL,
    include_auth=True
):

    mode = os.getenv("LLM_MODE", "mock").lower()

    if mode == "live":

        import requests

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise RuntimeError(
                "OPENROUTER_API_KEY is missing."
            )

        post_function = requests.post

    elif mode == "mock":

        api_key = "offline-mock"

        post_function = mock_llm.post

    else:
        raise ValueError(
            f"Unsupported LLM_MODE: {mode}"
        )

    headers = {
        "Content-Type": "application/json"
    }

    if include_auth:

        headers["Authorization"] = (
            f"Bearer {api_key}"
        )

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    rate_limits_seen = 0

    # Initial attempt + maximum 3 retries

    for attempt in range(4):

        LLM_STATS["total_requests"] += 1

        response = post_function(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )

        status = response.status_code

        if status == 200:

            result = response.json()

            choice = result["choices"][0]

            finish_reason = choice["finish_reason"]

            if finish_reason == "length":

                LLM_STATS["length_responses"] += 1

                print(
                    "Warning: finish_reason=length"
                )

            LLM_STATS["successful_requests"] += 1

            LLM_STATS["recovered_rate_limits"] += (
                rate_limits_seen
            )

            return choice["message"]["content"]

        elif status == 429:

            LLM_STATS["rate_limits"] += 1

            rate_limits_seen += 1

            if attempt == 3:

                raise RuntimeError(
                    "HTTP 429: Maximum retries exceeded."
                )

            wait_time = 0.05 * (2 ** attempt)

            time.sleep(wait_time)

        elif status == 400:

            raise RuntimeError(
                f"HTTP 400 Bad Request: {response.text}"
            )

        elif status == 401:

            raise RuntimeError(
                f"HTTP 401 Unauthorized: {response.text}"
            )

        elif status == 404:

            raise RuntimeError(
                f"HTTP 404 Not Found: {response.text}"
            )

        else:

            raise RuntimeError(
                f"HTTP {status}: {response.text}"
            )

