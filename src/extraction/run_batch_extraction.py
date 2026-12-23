
import json
from pathlib import Path

from src.extraction.prepare_risk_inputs import load_chunks
from src.extraction.gemini_client import client, MODEL_NAME
from src.extraction.risk_prompt import SYSTEM_PROMPT, build_risk_prompt
from src.extraction.process_risk_response import process_risk_response


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "risk_extractions"
OUTPUT_FILE = OUTPUT_DIR / "AAPL_2026-11-03_item_1a_risks.jsonl"
ERROR_FILE = OUTPUT_DIR / "AAPL_2026-11-03_item_1a_errors.jsonl"


def extract_risks(chunk: dict) -> list[dict]:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_risk_prompt(chunk)},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError("Groq returned an empty response.")

    raw_result = json.loads(response_text)

    return process_risk_response(raw_result, chunk)


def main():
    chunks = load_chunks()

    item_1a_chunks = [
        chunk for chunk in chunks
        if chunk["section"] == "item_1a"
    ]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    total_risks = 0
    successful_chunks = 0
    failed_chunks = 0

    # Start a fresh batch run.
    with OUTPUT_FILE.open("w", encoding="utf-8") as output, \
         ERROR_FILE.open("w", encoding="utf-8") as errors:

        for index, chunk in enumerate(item_1a_chunks, start=1):
            chunk_id = chunk["chunk_id"]

            print(
                f"\n[{index}/{len(item_1a_chunks)}] "
                f"Processing: {chunk_id}"
            )

            try:
                records = extract_risks(chunk)

                for record in records:
                    output.write(
                        json.dumps(record, ensure_ascii=False) + "\n"
                    )

                output.flush()

                total_risks += len(records)
                successful_chunks += 1

                print(f"Extracted risks: {len(records)}")

            except Exception as exc:
                failed_chunks += 1

                error_record = {
                    "chunk_id": chunk_id,
                    "error": str(exc),
                }

                errors.write(
                    json.dumps(error_record, ensure_ascii=False) + "\n"
                )
                errors.flush()

                print(f"FAILED: {exc}")

    print("\n========== BATCH SUMMARY ==========")
    print(f"Total chunks:       {len(item_1a_chunks)}")
    print(f"Successful chunks:  {successful_chunks}")
    print(f"Failed chunks:      {failed_chunks}")
    print(f"Total risks:        {total_risks}")
    print(f"\nRisk output: {OUTPUT_FILE}")
    print(f"Error log:   {ERROR_FILE}")


if __name__ == "__main__":
    main()
