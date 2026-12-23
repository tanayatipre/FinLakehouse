
import json

from src.extraction.prepare_risk_inputs import load_chunks
from src.extraction.gemini_client import client, MODEL_NAME
from src.extraction.risk_prompt import SYSTEM_PROMPT, build_risk_prompt
from src.extraction.process_risk_response import process_risk_response


def main():
    chunks = load_chunks()

    # Select the second Item 1A chunk.
    item_1a_chunks = [
        item for item in chunks
        if item["section"] == "item_1a"
    ]

    chunk = item_1a_chunks[8]

    print(f"Processing: {chunk['chunk_id']}")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": build_risk_prompt(chunk),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError("Groq returned an empty response.")

    raw_result = json.loads(response_text)

    validated_records = process_risk_response(
        raw_result,
        chunk,
    )

    print(f"\nExtracted risks: {len(validated_records)}")

    for index, risk in enumerate(validated_records, start=1):
        print(f"\nRisk {index}")
        print(f"Category: {risk['risk_category']}")
        print(f"Severity: {risk['severity']}")
        print(f"Description: {risk['risk_description']}")
        print(f"Evidence: {risk['evidence_quote']}")
        print(f"Chunk: {risk['chunk_id']}")


if __name__ == "__main__":
    main()
