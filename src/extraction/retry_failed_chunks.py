
import json
import time
from pathlib import Path

from src.extraction.prepare_risk_inputs import load_chunks
from src.extraction.gemini_client import client, MODEL_NAME
from src.extraction.risk_prompt import SYSTEM_PROMPT, build_risk_prompt
from src.extraction.process_risk_response import process_risk_response


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "risk_extractions"

OUTPUT_FILE = OUTPUT_DIR / "AAPL_2026-11-03_item_1a_risks.jsonl"
ERROR_FILE = OUTPUT_DIR / "AAPL_2026-11-03_item_1a_retry_errors.jsonl"

FAILED_CHUNK_IDS = {
    "AAPL_2026-11-03_item_1a_0006",

}


def extract_risks(chunk):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_risk_prompt(chunk)},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError("Groq returned an empty response.")

    return process_risk_response(json.loads(content), chunk)


def main():
    chunks = load_chunks()

    failed_chunks = [
        chunk for chunk in chunks
        if chunk["chunk_id"] in FAILED_CHUNK_IDS
    ]

    recovered = 0
    failed = 0

    with OUTPUT_FILE.open("a", encoding="utf-8") as output, \
         ERROR_FILE.open("w", encoding="utf-8") as errors:

        for chunk in failed_chunks:
            chunk_id = chunk["chunk_id"]

            print(f"\nProcessing: {chunk_id}")

            for attempt in range(1, 4):
                try:
                    records = extract_risks(chunk)

                    for record in records:
                        output.write(
                            json.dumps(record, ensure_ascii=False) + "\n"
                        )

                    output.flush()

                    recovered += 1
                    print(f"Recovered: {len(records)} risks")
                    break

                except Exception as exc:
                    message = str(exc)
                    print(f"Attempt {attempt} failed: {message}")

                    is_rate_limit = (
                        "429" in message or "rate limit" in message.lower()
                    )

                    if is_rate_limit and attempt < 3:
                        wait_seconds = 15 * attempt
                        print(f"Waiting {wait_seconds} seconds...")
                        time.sleep(wait_seconds)
                        continue

                    errors.write(json.dumps({
                        "chunk_id": chunk_id,
                        "attempt": attempt,
                        "error": message,
                    }) + "\n")
                    errors.flush()

                    if attempt == 3 or not is_rate_limit:
                        failed += 1
                        break

    print("\n========== RECOVERY SUMMARY ==========")
    print(f"Chunks selected: {len(failed_chunks)}")
    print(f"Recovered:       {recovered}")
    print(f"Still failed:    {failed}")
    print(f"Output:          {OUTPUT_FILE}")
    print(f"Errors:          {ERROR_FILE}")


if __name__ == "__main__":
    main()
