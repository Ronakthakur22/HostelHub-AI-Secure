# ================================================
# retrieval.py - the "R" in RAG (Retrieval-Augmented Generation)
#
# RAG in simple words:
#   1. RETRIEVE: find the few documents that match the question
#   2. AUGMENT : put only those documents in the AI prompt
#   3. GENERATE: the AI writes an answer using them
#
# SECURITY: the list of documents is built FIRST, using the logged-in
# user's role from the database. A student's list never contains
# admin documents, so the AI can never "see" them for a student.
# ================================================

import math
import re

from app.constants import DAYS
from app.models import KnowledgeDoc
from app.services.queries import visible_notices, get_mess_menu, find_complaints
from app.utils import today_name

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "to", "of", "in", "on", "at", "for", "and",
    "or", "it", "this", "that", "what", "when", "where", "who", "how", "do", "does", "can", "i", "me",
    "my", "you", "your", "we", "our", "there", "any", "about", "tell", "please", "hostel", "with", "if",
    "get", "has", "have", "will", "which", "much", "many", "so", "us", "from", "by", "as", "am",
}

MIN_SCORE = 0.8


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    tokens = []
    for word in words:
        if word in STOPWORDS or len(word) < 2:
            continue
        # very simple stemming: "complaints" -> "complaint"
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        tokens.append(word)
    return tokens


def build_passages(db, user):
    # Builds the list of text pieces this user is ALLOWED to see.
    passages = []

    # 1. knowledge documents (admins can also read the "admin" ones)
    levels = ["public"]
    if user.role == "admin":
        levels.append("admin")
    docs = db.query(KnowledgeDoc).filter(KnowledgeDoc.access_level.in_(levels)).all()
    for doc in docs:
        passages.append({"source": doc.title, "text": doc.content})

    # 2. notices (students never get staff-only notices)
    for notice in visible_notices(db, user):
        passages.append({"source": "Notice: " + notice.title,
                         "text": notice.title + ". " + notice.body})

    # 3. mess menu
    for m in get_mess_menu(db):
        text = ("Breakfast: " + m.breakfast + ". Lunch: " + m.lunch +
                ". Snacks: " + m.snacks + ". Dinner: " + m.dinner + ".")
        passages.append({"source": "Mess menu: " + m.day, "text": text})

    # 4. the student's OWN complaints. We only add the code, category, priority and status
    #    (no description, no name) and the student id comes from the session, not the question.
    if user.role == "student" and user.student is not None:
        rows = find_complaints(db, student_id=user.student.id)
        if rows:
            parts = [c.code + " (" + c.category + ", " + c.priority + " priority) is " + c.status for c in rows]
            passages.append({"source": "Your complaints",
                             "text": "Status of your complaints: " + "; ".join(parts) + "."})

    return passages


def retrieve(question, passages, top_k=3):
    # score every passage and return the best few (a small TF-IDF style search)
    question_tokens = set(tokenize(question))

    # "today" / "tomorrow" -> add the day name so the mess menu matches
    lowered = question.lower()
    if "today" in lowered or "tonight" in lowered:
        question_tokens.add(today_name().lower())
    if "tomorrow" in lowered:
        index = DAYS.index(today_name())
        question_tokens.add(DAYS[(index + 1) % 7].lower())

    if not question_tokens or not passages:
        return []

    passage_tokens = [set(tokenize(p["source"] + " " + p["text"])) for p in passages]

    # in how many passages does each word appear? (rare words are more important)
    doc_count = {}
    for tokens in passage_tokens:
        for token in tokens:
            doc_count[token] = doc_count.get(token, 0) + 1

    total = len(passages)
    scored = []
    for passage, tokens in zip(passages, passage_tokens):
        score = 0.0
        for token in question_tokens & tokens:
            score += math.log((total + 1) / doc_count[token])
        if score >= MIN_SCORE:
            scored.append((score, passage))

    # if the question is about one particular day, do not show the menu of other days
    day_words = {d.lower() for d in DAYS} & question_tokens
    if day_words:
        scored = [pair for pair in scored
                  if not pair[1]["source"].startswith("Mess menu: ")
                  or pair[1]["source"].replace("Mess menu: ", "").lower() in day_words]

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [passage for score, passage in scored[:top_k]]
