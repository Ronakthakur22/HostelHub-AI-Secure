# ================================================
# assistant.py - the secure hostel assistant
#
# Steps for every question:
#   1. check the question for prompt injection  (block / log)
#   2. hide personal info in the question       (PII redaction)
#   3. build the documents THIS user may see    (authorization in the backend)
#   4. find the best documents                  (retrieval)
#   5. ask the AI model (or use basic search if the AI is unavailable)
#   6. validate the answer before showing it
# The user's role and id always come from the login session, never from the question.
# ================================================

from app.ai.llm_client import ask_llm
from app.ai.output_validation import validate_output
from app.ai.prompts import (SYSTEM_PROMPT, REFUSAL_MESSAGE, SAFE_FALLBACK_MESSAGE, NO_INFO_MESSAGE)
from app.ai.retrieval import build_passages, retrieve
from app.config import settings
from app.models import KnowledgeDoc, Notice, User
from app.security.pii import redact_pii, redact_names
from app.security.prompt_injection import check_prompt
from app.services.events import log_security_event
from app.utils import clean_text


def make_reply(answer, mode, risk_level, sources=None, note=None):
    return {"answer": answer, "mode": mode, "risk_level": risk_level,
            "sources": sources or [], "note": note}


def describe_counts(counts):
    # {"phone": 1, "email": 2} -> "phone=1, email=2"
    return ", ".join(name + "=" + str(number) for name, number in counts.items())


def get_protected_texts(db, user):
    # texts that this user must never see in an answer (defense in depth)
    if user.role == "admin":
        return []
    texts = [d.content for d in db.query(KnowledgeDoc).filter(KnowledgeDoc.access_level == "admin").all()]
    texts += [n.body for n in db.query(Notice).filter(Notice.audience == "admin").all()]
    return texts


def shorten(text, limit=350):
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0] + "..."


def answer_question(db, user, question, request=None):
    question = clean_text(question)

    # ---------- step 1: prompt injection check ----------
    check = check_prompt(question)
    safe_snippet = redact_pii(question)[0][:80]       # never log raw personal data

    if check["flagged"]:
        log_security_event(
            db, "suspicious_prompt", request=request, user=user,
            detail="rules=" + ",".join(check["matched_rules"]) + "; text=" + safe_snippet,
            severity="critical" if check["blocked"] else "warning",
            risk_score=check["risk_score"],
        )
    if check["blocked"]:
        return make_reply(REFUSAL_MESSAGE, "blocked", check["risk_level"])

    # ---------- step 2: hide personal information ----------
    clean_question, pii_counts = redact_pii(question)
    student_names = [u.full_name for u in db.query(User).filter(User.role == "student").all()]
    clean_question, name_count = redact_names(clean_question, student_names)
    if name_count:
        pii_counts["name"] = name_count
    if pii_counts:
        log_security_event(db, "pii_detected", request=request, user=user,
                           detail="in question, hidden before AI: " + describe_counts(pii_counts),
                           severity="info")

    # ---------- step 3: documents this user is allowed to see ----------
    passages = []
    for passage in build_passages(db, user):
        # documents can contain injection text too ("indirect" prompt injection)
        passage_check = check_prompt(passage["text"])
        if passage_check["blocked"]:
            log_security_event(db, "suspicious_prompt", request=request, user=user,
                               detail="document skipped: " + passage["source"][:80] + "; rules=" +
                                      ",".join(passage_check["matched_rules"]),
                               severity="critical", risk_score=passage_check["risk_score"])
            continue
        text, _ = redact_pii(passage["text"])
        text, _ = redact_names(text, student_names)
        passages.append({"source": passage["source"], "text": text})

    # ---------- step 4: find the best documents ----------
    best = retrieve(clean_question, passages, top_k=3)
    if not best:
        return make_reply(NO_INFO_MESSAGE, "no_info", check["risk_level"])
    sources = [p["source"] for p in best]

    # ---------- step 5: ask the AI model (or fall back) ----------
    context = "\n\n".join("[" + str(i + 1) + "] " + p["source"] + "\n" + p["text"]
                          for i, p in enumerate(best))
    user_message = "<context>\n" + context + "\n</context>\n\n<question>\n" + clean_question + "\n</question>"

    mode = "llm"
    note = None
    try:
        raw_answer = ask_llm(SYSTEM_PROMPT, user_message)
    except Exception:
        # the chat must never crash because the AI provider has a problem
        raw_answer = None

    if raw_answer is None:
        mode = "retrieval_only"
        if settings.llm_provider:
            note = "The AI model is not available right now. Showing matching hostel information instead."
        else:
            note = "Basic search mode: no AI model is connected."
        raw_answer = "Here is what I found in the hostel information:\n\n" + \
                     "\n\n".join("- " + p["source"] + ": " + shorten(p["text"]) for p in best)

    # ---------- step 6: validate the answer ----------
    result = validate_output(raw_answer, protected_texts=get_protected_texts(db, user))

    if not result["ok"]:
        log_security_event(db, "output_blocked", request=request, user=user,
                           detail="AI answer rejected: " + ",".join(result["reasons"]),
                           severity="critical")
        return make_reply(SAFE_FALLBACK_MESSAGE, "validation_failed", check["risk_level"])

    if result["pii_counts"]:
        log_security_event(db, "pii_detected", request=request, user=user,
                           detail="in AI answer, hidden: " + describe_counts(result["pii_counts"]),
                           severity="warning")

    return make_reply(result["text"], mode, check["risk_level"], sources, note)
