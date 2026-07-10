# 🎯 UPSC Prelims 2027 — Roadmap & Practice Platform

A personal Streamlit app to take you from **zero to Prelims-ready**. GS Paper 1 only.

## Run it

```bash
cd upsc-prelims-tracker
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser (usually http://localhost:8501).

## What's inside (6 tabs)

- **🗺️ Roadmap** — an 11-month, 5-phase plan (Jul 2026 → Prelims May 2027) with a live syllabus-completion bar.
- **📚 Subjects** — every subject with curated resources (books/NCERTs/websites), a topic checklist, and inline practice questions with explanations.
- **✅ Syllabus** — bird's-eye completion view: per-subject bars + overall %. Confetti at 100%.
- **📝 Mock Test** — generate a Prelims-style test (any subject or full syllabus, 5–25 Qs, PYQ-only option). Auto-scored with **1/3 negative marking**, full review with explanations.
- **📊 Analysis** — question-bank pattern (subject weightage, difficulty, top topics) **and** your performance over time (score trend, subject-wise accuracy, weakest-subject flag).
- **🌐 GK Zone** — random flashcards, static GK quick-reference, and a daily current-affairs habit tracker.

## Data — everything is editable JSON in `/data`

- `syllabus.json` — subjects, resources, topics
- `roadmap.json` — the phase-wise plan
- `questions.json` — the question bank. **Add your own questions here** — just copy the format. The whole app (practice, tests, analysis) scales automatically.
- `progress.json` — auto-created; stores your ticked topics, test history and CA log.

## How to grow it

Add questions to `questions.json` with this shape:

```json
{
  "subject": "Polity", "topic": "Parliament", "tag": "PYQ",
  "difficulty": "Medium", "q": "Question text...",
  "options": ["A", "B", "C", "D"], "answer": 1,
  "exp": "Explanation shown after answering."
}
```

`answer` is the 0-based index of the correct option. `tag` is `PYQ` or `Practice`.

---
Starter bank: ~15 questions per subject across Polity, History, Geography, Economy, Environment, Science & Tech, and Current Affairs. Keep adding — the platform does the rest. 🚀
