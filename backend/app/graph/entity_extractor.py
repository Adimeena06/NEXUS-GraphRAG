import json
import re

from app.graph.extraction_schema import (
    EntityMention,
    RelationMention,
    ExtractionResult
)
from app.llm.gemini_client import gemini_client


class EntityExtractor:

    def extract(
        self,
        chunk_id: str,
        text: str,
        language: str = "auto"
    ) -> ExtractionResult:

        if not chunk_id or not text.strip():
            raise ValueError("Chunk ID and text are required")

        prompt = f"""
Extract entities and explicitly supported relationships
from this document.

Language: {language}
Supported languages: English, Hindi and Hinglish.

Rules:
- Preserve entity names exactly as written.
- Entity types: PERSON, ORGANIZATION, TECHNOLOGY,
  CONCEPT, LOCATION, EVENT, DATE.
- Do not calculate character offsets.
- Relationships must have exact supporting evidence.
- Evidence must be copied exactly from the document.
- Extraction confidence must be between 0 and 1.
- Confidence measures extraction certainty, not factual truth.
- Never invent information.

Return only JSON:

{{
  "language": "English",
  "entities": [
    {{
      "name": "Artificial Intelligence",
      "entity_type": "TECHNOLOGY"
    }}
  ],
  "relationships": [
    {{
      "source_entity": "Artificial Intelligence",
      "target_entity": "Machine Learning",
      "relation_type": "USES",
      "evidence": "Exact supporting sentence",
      "extraction_confidence": 0.95
    }}
  ]
}}

DOCUMENT:
{text}
"""

        response = gemini_client.generate(prompt)

        cleaned = response.strip()
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )
        cleaned = re.sub(r"\s*```$", "", cleaned)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Gemini returned invalid JSON"
            ) from error

        entities = []
        entity_lookup = {}

        for item in data.get("entities", []):

            name = item.get("name", "").strip()

            if not name:
                continue

            matches = list(
                re.finditer(
                    re.escape(name),
                    text,
                    re.IGNORECASE
                )
            )

            if not matches:
                continue

            for match in matches:
                entity = EntityMention(
                    name=text[match.start():match.end()],
                    entity_type=item["entity_type"].upper(),
                    start_char=match.start(),
                    end_char=match.end()
                )

                entities.append(entity)
                entity_lookup.setdefault(
                    name.casefold(),
                    entity.name
                )

        relationships = []

        for item in data.get("relationships", []):

            source = item.get("source_entity", "").casefold()
            target = item.get("target_entity", "").casefold()
            evidence = item.get("evidence", "")

            if source not in entity_lookup:
                continue

            if target not in entity_lookup:
                continue

            if not evidence or not isinstance(evidence, str):
                continue

            evidence_start = text.find(evidence)

            if evidence_start == -1:
                continue

            evidence_end = evidence_start + len(evidence)

            confidence = item.get("extraction_confidence")

            relationships.append(
                RelationMention(
                    source_entity=entity_lookup[source],
                    target_entity=entity_lookup[target],
                    relation_type=item["relation_type"].upper(),
                    evidence=evidence,
                    evidence_start_char=evidence_start,
                    evidence_end_char=evidence_end,
                    extraction_confidence=confidence
                )
            )

        return ExtractionResult(
            chunk_id=chunk_id,
            language=data.get("language", language),
            entities=entities,
            relationships=relationships
        )


entity_extractor = EntityExtractor()
