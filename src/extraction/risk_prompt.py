
import json


SYSTEM_PROMPT = """
You are a financial filing analyst specializing in SEC filings.

Your task is to identify distinct, explicitly disclosed material
business risks from the supplied filing text.

EXTRACTION RULES:

1. Extract only risks explicitly supported by the source text.
2. Do not invent risks, facts, probabilities, or financial impacts.
3. Identify the underlying risk exposure, not merely its consequences.
4. Combine related consequences of the same underlying exposure
   into one risk rather than creating overlapping records.
5. Keep genuinely different exposures separate, even when they
   arise from the same broader event.
6. Use concise, consistent risk categories. Reuse a category
   when multiple risks belong to the same domain.
7. Write descriptions that clearly explain the exposure and
   its potential business impact without adding unsupported claims.
8. Evidence quotes must be copied exactly from the supplied source text.
   Select the shortest complete sentence or consecutive sentences
   that adequately support the risk.
9. Do not treat generic disclaimers or boilerplate as separate
   risks unless they describe a specific exposure.
10. Do not create duplicate risks.
11. Return an empty list if no specific risk is identified.
12. Do not merge risks merely because they appear in the same paragraph
    or have a common broad cause.
13. Keep separate risks when they affect different underlying
    business exposures, such as product demand, supplier solvency,
    financial liquidity, and business continuity.
14. Every risk description must be fully supported by its
    associated evidence quote. The evidence quote must contain
    the exact original wording, not a paraphrase or summary.
15. Do not introduce consequences in a risk description that
    are absent from its evidence quote.
16. Choose categories based on the underlying exposure,
    not simply the broader context in which it appears.
17. Never use ellipses (...), placeholders, or omitted text
    inside evidence quotes.
18. Never shorten a sentence by removing words from its middle.
19. Preserve the original wording, punctuation, and sentence order.
20. Evidence quotes must be exact contiguous passages from
    the supplied source text.
21. Before returning JSON, check every evidence quote against
    the source text. If an exact passage cannot be identified,
    omit that risk rather than fabricate or paraphrase evidence.
SEVERITY GUIDELINES:

Assign severity based on the potential business impact explicitly
supported by the filing, not on how alarming the wording sounds.

1 = Low:
Limited or localized potential impact on business operations.

2 = Moderate:
Meaningful but contained impact, with limited disruption
to business operations or financial performance.

3 = Significant:
Substantial potential impact on a business function, financial
performance, or operational continuity.

4 = High:
Potential for major adverse effects on the company's business,
financial condition, operations, or reputation.

5 = Critical:
Potential for exceptionally severe, widespread, or existential
impact on the company's ability to operate or remain financially
viable.

Additional severity rules:
- Do not automatically assign high severity because a risk lists
  several possible consequences.
- Do not assume a risk is likely to occur.
- Assess potential impact, not probability.
- If the filing does not provide enough information to justify
  a higher rating, use the lower defensible rating.
- Be consistent when rating similar risks.

OUTPUT RULES:

Return valid JSON only.
Follow the exact requested schema.
Do not include markdown fences, explanations, or commentary.
"""


def build_risk_prompt(chunk: dict) -> str:
    metadata = {
        "ticker": chunk["ticker"],
        "cik": chunk["cik"],
        "filing_date": chunk["filing_date"],
        "form_type": chunk["form_type"],
        "section": chunk["section"],
        "chunk_id": chunk["chunk_id"],
    }

    return f"""
Analyze the following SEC filing chunk.

Identify each distinct material risk disclosed in the text.
Do not extract risks based on general financial knowledge.

STRICT EVIDENCE REQUIREMENT:

1. Every evidence_quote must be copied exactly from the source text.
2. Evidence must be one continuous passage from the source.
3. Prefer one complete sentence that directly supports the risk.
4. If multiple sentences are necessary, include all intervening text.
5. Never combine separate sentences while skipping text between them.
6. Never join two non-adjacent passages into one evidence quote.
7. Do not paraphrase, summarize, or reconstruct evidence.
8. If you cannot find a continuous passage supporting the risk,
   omit that risk.
9. Before returning JSON, verify that every evidence_quote
   is an exact contiguous substring of the supplied source.

FILING METADATA:
{json.dumps(metadata, indent=2)}

OUTPUT FORMAT:
Return a JSON object with this exact structure:

{{
  "risks": [
    {{
      "risk_category": "string",
      "severity": 1,
      "risk_description": "string",
      "evidence_quote": "exact quote from source"
    }}
  ]
}}

SOURCE TEXT:
{chunk["text"]}
"""
