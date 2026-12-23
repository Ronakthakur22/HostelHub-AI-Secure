# The AI assistant endpoint

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.ai.assistant import answer_question
from app.config import settings
from app.database import get_db
from app.schemas.ai import AssistantRequest, AssistantResponse
from app.security.dependencies import require_user
from app.security.rate_limit import assistant_limiter
from app.services.events import log_security_event

router = APIRouter(prefix="/api/assistant", tags=["AI Assistant"])


@router.post("/ask", response_model=AssistantResponse)
def ask(data: AssistantRequest, request: Request, db: Session = Depends(get_db),
        user=Depends(require_user)):
    # limit how often one user can call the assistant (also protects AI cost)
    if not assistant_limiter.is_allowed("user:" + str(user.id), settings.assistant_max,
                                        settings.assistant_window_seconds):
        log_security_event(db, "rate_limited", request=request, user=user,
                           detail="too many assistant questions")
        raise HTTPException(status_code=429, detail="You are asking too fast. Please wait a moment.")

    return answer_question(db, user, data.question, request)
