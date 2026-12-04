import json
from config import GROQ_API_KEY, GROQ_MODEL

KEYWORDS = {
    "Cardiology": ("chest", "heart", "palpitation", "blood pressure", "breathless"),
    "Orthopedics": ("bone", "joint", "back pain", "knee", "fracture", "sprain"),
    "Dermatology": ("skin", "rash", "itch", "acne", "hair"),
    "Pediatrics": ("child", "baby", "infant", "toddler"),
}


def keyword_suggestion(symptoms):
    text = (symptoms or "").lower()
    for department, words in KEYWORDS.items():
        if any(word in text for word in words):
            return {"department": department, "source": "keyword"}
    return {"department": "General Medicine", "source": "keyword"}


def suggest_department(symptoms):
    """Best-effort Groq triage, always falling back safely without an API key."""
    fallback = keyword_suggestion(symptoms)
    if not GROQ_API_KEY or not symptoms.strip():
        return fallback
    try:
        from urllib.request import Request, urlopen
        request = Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps({
            "model": GROQ_MODEL,
            "messages": [{"role": "system", "content": "Reply with only one department: General Medicine, Cardiology, Orthopedics, Dermatology, or Pediatrics."}, {"role": "user", "content": symptoms}],
            "temperature": 0,
        }).encode(), headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"})
        answer = json.loads(urlopen(request, timeout=5).read())["choices"][0]["message"]["content"].strip()
        if answer in {"General Medicine", "Cardiology", "Orthopedics", "Dermatology", "Pediatrics"}:
            return {"department": answer, "source": "Groq AI"}
    except Exception:
        pass
    return fallback
