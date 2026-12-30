
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class EntityMention(BaseModel):
    name: str = Field(min_length=1)
    entity_type: str = Field(min_length=1)
    start_char: int = Field(ge=0)
    end_char: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_offsets(self):
        if self.end_char <= self.start_char:
            raise ValueError("end_char must be greater than start_char")
        return self


class RelationMention(BaseModel):
    source_entity: str = Field(min_length=1)
    target_entity: str = Field(min_length=1)
    relation_type: str = Field(min_length=1)
    evidence: str = Field(min_length=1)

    evidence_start_char: int = Field(ge=0)
    evidence_end_char: int = Field(gt=0)

    extraction_confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0
    )

    @model_validator(mode="after")
    def validate_evidence_offsets(self):
        if self.evidence_end_char <= self.evidence_start_char:
            raise ValueError(
                "evidence_end_char must be greater than evidence_start_char"
            )
        return self


class ExtractionResult(BaseModel):
    chunk_id: str = Field(min_length=1)
    language: str = "auto"

    entities: List[EntityMention] = Field(default_factory=list)
    relationships: List[RelationMention] = Field(default_factory=list)


class ExtractionRequest(BaseModel):
    chunk_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    language: str = "auto"
