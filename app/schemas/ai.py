from typing import List, Optional

from pydantic import BaseModel, field_validator

from app.utils import clean_text


class AssistantRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def v_question(cls, value):
        value = clean_text(value)
        if len(value) < 2 or len(value) > 500:
            raise ValueError("Question must be 2 to 500 characters")
        return value


class AssistantResponse(BaseModel):
    answer: str
    mode: str                    # llm / retrieval_only / blocked / no_info / validation_failed
    risk_level: str              # none / low / medium / high
    sources: List[str] = []
    note: Optional[str] = None
