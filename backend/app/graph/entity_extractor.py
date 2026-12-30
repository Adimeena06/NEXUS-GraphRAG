import json
import re

from app.graph.extraction_schema import (
    EntityMention,
    RelationMention,
    ExtractionResult
)
from app.llm.gemini_client import gemini_client


class EntityExtractor:

    def extract(self, chunk_id: str, text: str) -> ExtractionResult:

        if not text.strip():
            raise ValueError("Text cannot be empty")

        prompt = f"""
Extract entities and explicitly supported relationships
from this document.

Languages: English, Hindi and Hinglish.

Rules:
- Preserve entity names exactly as written.
- Entity types: PERSON, ORGANIZATION, TECHNOLOGY,
  CONCEPT, LOCATION, EVENT, DATE.
- Do not calculate character offsets.
- Relationships must have exact supporting evidence.
- Never invent information.

Return only JSON:

{{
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
      "evidence": "Exact supporting sentence"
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

        # Locate entity names in original text
        entities = []
        entity_lookup = {}

        for item in data.get("entities", []):

            name = item["name"].strip()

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
                print("Skipping entity not found in text:", name)
                continue

            for match in matches:
                entity = EntityMention(
                    name=text[match.start():match.end()],
                    entity_type=item["entity_type"].upper(),
                    start_char=match.start(),
                    end_char=match.end()
                )

                entities.append(entity)
                entity_lookup.setdefault(name.lower(), entity.name)

        # Validate and build relationships
        relationships = []

        for item in data.get("relationships", []):

            source = item["source_entity"].lower()
            target = item["target_entity"].lower()
            evidence = item["evidence"]

            if source not in entity_lookup:
                continue

            if target not in entity_lookup:
                continue

            if evidence not in text:
                continue

            relationships.append(
                RelationMention(
                    source_entity=entity_lookup[source],
                    target_entity=entity_lookup[target],
                    relation_type=item["relation_type"].upper(),
                    evidence=evidence
                )
            )

        return ExtractionResult(
            chunk_id=chunk_id,
            entities=entities,
            relationships=relationships
        )


entity_extractor = EntityExtractor()
