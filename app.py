"""
UPSC Prelims 2027 — Roadmap & Practice Platform
Run with:  streamlit run app.py
"""
import json
import os
import random
from datetime import datetime, date

import pandas as pd
import streamlit as st

# ----------------------------------------------------------------------------
# Paths & data loading
# ----------------------------------------------------------------------------
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
PROGRESS_FILE = os.path.join(DATA, "progress.json")
EXAM_DATE = date(2027, 5, 23)  # tentative Prelims 2027 date


@st.cache_data
def load_json(name):
    with open(os.path.join(DATA, name), "r", encoding="utf-8") as f:
        return json.load(f)


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"topics_done": {}, "test_history": []}


def save_progress(p):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(p, f, indent=2)


syllabus = load_json("syllabus.json")
roadmap = load_json("roadmap.json")
questions = load_json("questions.json")

if "progress" not in st.session_state:
    st.session_state.progress = load_progress()

# ----------------------------------------------------------------------------
# Page config & styling
# ----------------------------------------------------------------------------
st.set_page_config(page_title="UPSC Prelims 2027 Tracker", page_icon="🎯", layout="wide")

st.markdown(
    """
    <style>
    .big-title { font-size: 2.1rem; font-weight: 800; margin-bottom: 0; }
    .subtle { color: #6b7280; }
    .metric-card { background:#f8fafc; border:1px solid #e5e7eb; border-radius:14px;
                   padding:16px 18px; }
    .res-card { background:#ffffff; border:1px solid #e5e7eb; border-left:4px solid #6366f1;
                border-radius:10px; padding:12px 16px; margin-bottom:10px; }
    div[data-testid="stExpander"] { border-radius:10px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def total_topics():
    return sum(len(v["topics"]) for v in syllabus.values())


def done_count(subject=None):
    td = st.session_state.progress["topics_done"]
    if subject:
        return sum(1 for k, v in td.items() if v and k.startswith(subject + "||"))
    return sum(1 for v in td.values() if v)


def is_done(subject, topic):
    return st.session_state.progress["topics_done"].get(f"{subject}||{topic}", False)


def set_done(subject, topic, value):
    st.session_state.progress["topics_done"][f"{subject}||{topic}"] = value
    save_progress(st.session_state.progress)


# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
days_left = (EXAM_DATE - date.today()).days
c1, c2, c3, c4 = st.columns([3, 1.2, 1.2, 1.2])
with c1:
    st.markdown('<p class="big-title">🎯 UPSC Prelims 2027 — Command Center</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtle">GS Paper 1 · Roadmap → Study → Test → Analyse. You\'ve got this.</p>', unsafe_allow_html=True)
with c2:
    st.metric("Days to Prelims", f"{days_left}")
with c3:
    pct = round(100 * done_count() / total_topics())
    st.metric("Syllabus done", f"{pct}%")
with c4:
    st.metric("Tests taken", len(st.session_state.progress["test_history"]))

st.divider()

tabs = st.tabs(
    ["🗺️ Roadmap", "📚 Subjects", "✅ Syllabus", "📝 Mock Test", "📊 Analysis", "🌐 GK Zone"]
)

# ----------------------------------------------------------------------------
# TAB 1 — Roadmap
# ----------------------------------------------------------------------------
with tabs[0]:
    st.subheader("Your 11-Month Optimistic Roadmap")
    st.caption("Starting from scratch in July 2026 → Prelims May 2027. Steady beats frantic.")
    overall = 100 * done_count() / total_topics()
    st.progress(overall / 100, text=f"Overall syllabus completion: {overall:.0f}%")

    for i, ph in enumerate(roadmap):
        with st.expander(f"**{ph['phase']}**  ·  {ph['months']}", expanded=(i == 0)):
            st.markdown(f"**Focus:** {ph['focus']}")
            for d in ph["details"]:
                st.markdown(f"- {d}")

    st.info(
        "**Golden rules:** 1) NCERTs first, then standard books. 2) Revise 3× — first "
        "reading is 30% of the work. 3) PYQs are the best guide to what UPSC actually asks. "
        "4) Accuracy over attempts in the exam (negative marking). 5) Daily newspaper is non-negotiable."
    )

# ----------------------------------------------------------------------------
# TAB 2 — Subjects
# ----------------------------------------------------------------------------
with tabs[1]:
    st.subheader("Study each subject — resources, topics, and practice")
    subj = st.selectbox(
        "Choose a subject",
        list(syllabus.keys()),
        format_func=lambda s: f"{syllabus[s]['icon']} {s}",
    )
    data = syllabus[subj]
    sdone = done_count(subj)
    stotal = len(data["topics"])
    st.progress(sdone / stotal, text=f"{subj}: {sdone}/{stotal} topics completed")

    st.markdown("#### 📖 Resources to cover this subject")
    for r in data["resources"]:
        st.markdown(
            f'<div class="res-card"><b>{r["name"]}</b> '
            f'<span class="subtle">· {r["type"]}</span><br>'
            f'<span class="subtle">{r["note"]}</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown("#### 🧭 Topics — tick as you finish, then hit practice")
    for t in data["topics"]:
        cc1, cc2 = st.columns([6, 1])
        with cc1:
            checked = st.checkbox(t, value=is_done(subj, t), key=f"chk_{subj}_{t}")
            if checked != is_done(subj, t):
                set_done(subj, t, checked)
                st.rerun()

    # subject-level practice
    st.markdown("#### 🎯 Quick practice for this subject")
    sq = [q for q in questions if q["subject"] == subj]
    st.caption(f"{len(sq)} questions available ({sum(1 for q in sq if q['tag']=='PYQ')} PYQ-style).")
    if st.button(f"Practice {subj} questions", key=f"prac_{subj}"):
        st.session_state.practice_subj = subj
    if st.session_state.get("practice_subj") == subj:
        for idx, q in enumerate(sq):
            with st.expander(f"Q{idx+1}. [{q['tag']} · {q['difficulty']}] {q['q'].splitlines()[0][:80]}"):
                st.markdown(q["q"].replace("\n", "  \n"))
                choice = st.radio(
                    "Select:", q["options"], key=f"sp_{subj}_{idx}", index=None
                )
                if choice is not None:
                    if q["options"].index(choice) == q["answer"]:
                        st.success("Correct! ✅")
                    else:
                        st.error(f"Not quite. Answer: **{q['options'][q['answer']]}**")
                    st.info(q["exp"])

# ----------------------------------------------------------------------------
# TAB 3 — Syllabus tracker
# ----------------------------------------------------------------------------
with tabs[2]:
    st.subheader("Syllabus completion — bird's-eye view")
    rows = []
    for s, v in syllabus.items():
        d = done_count(s)
        tot = len(v["topics"])
        rows.append(
            {"Subject": f"{v['icon']} {s}", "Done": d, "Total": tot, "Percent": round(100 * d / tot)}
        )
    df = pd.DataFrame(rows)

    overall = 100 * done_count() / total_topics()
    st.progress(overall / 100, text=f"🏁 Overall: {done_count()}/{total_topics()} topics ({overall:.0f}%)")

    st.markdown("#### Per-subject progress")
    for _, r in df.iterrows():
        st.markdown(f"**{r['Subject']}** — {r['Done']}/{r['Total']} ({r['Percent']}%)")
        st.progress(r["Percent"] / 100)

    st.markdown("#### Completion chart")
    chart_df = df.set_index("Subject")[["Percent"]]
    st.bar_chart(chart_df, height=320)

    if overall == 100:
        st.balloons()
        st.success("Full syllabus completed — now it's all revision and mocks. Outstanding work! 🎉")

# ----------------------------------------------------------------------------
# TAB 4 — Mock Test
# ----------------------------------------------------------------------------
with tabs[3]:
    st.subheader("Take a Prelims-style mock test")
    st.caption("GS Paper 1 style · 1/3 negative marking simulated · pick scope and length.")

    colA, colB, colC = st.columns(3)
    with colA:
        scope = st.selectbox("Scope", ["Full syllabus (all subjects)"] + list(syllabus.keys()))
    with colB:
        n = st.slider("Number of questions", 5, min(25, len(questions)), 10)
    with colC:
        only_pyq = st.checkbox("PYQ-style only", value=False)

    if st.button("🚀 Start / Regenerate Test", type="primary"):
        pool = questions if scope.startswith("Full") else [q for q in questions if q["subject"] == scope]
        if only_pyq:
            pool = [q for q in pool if q["tag"] == "PYQ"]
        pool = pool.copy()
        random.shuffle(pool)
        st.session_state.test_q = pool[: min(n, len(pool))]
        st.session_state.test_submitted = False

    if "test_q" in st.session_state and st.session_state.test_q:
        with st.form("mock_form"):
            answers = {}
            for i, q in enumerate(st.session_state.test_q):
                st.markdown(f"**Q{i+1}. [{q['subject']}]**  \n{q['q'].replace(chr(10), '  '+chr(10))}")
                answers[i] = st.radio(
                    "Options", q["options"], key=f"mock_{i}", index=None, label_visibility="collapsed"
                )
                st.markdown("---")
            submitted = st.form_submit_button("✅ Submit Test")

        if submitted:
            correct = wrong = skipped = 0
            for i, q in enumerate(st.session_state.test_q):
                ans = answers[i]
                if ans is None:
                    skipped += 1
                elif q["options"].index(ans) == q["answer"]:
                    correct += 1
                else:
                    wrong += 1
            total_q = len(st.session_state.test_q)
            # UPSC: +2 correct, -0.66 wrong (scaled to 2 marks/question)
            score = correct * 2 - wrong * (2 / 3)
            max_score = total_q * 2
            record = {
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "scope": scope,
                "total": total_q,
                "correct": correct,
                "wrong": wrong,
                "skipped": skipped,
                "score": round(score, 2),
                "max_score": max_score,
                "subjects": {},
            }
            for q in st.session_state.test_q:
                record["subjects"].setdefault(q["subject"], {"c": 0, "w": 0, "s": 0})
            for i, q in enumerate(st.session_state.test_q):
                ans = answers[i]
                key = q["subject"]
                if ans is None:
                    record["subjects"][key]["s"] += 1
                elif q["options"].index(ans) == q["answer"]:
                    record["subjects"][key]["c"] += 1
                else:
                    record["subjects"][key]["w"] += 1
            st.session_state.progress["test_history"].append(record)
            save_progress(st.session_state.progress)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Score", f"{record['score']} / {max_score}")
            m2.metric("Correct", correct)
            m3.metric("Wrong", wrong)
            m4.metric("Skipped", skipped)
            acc = round(100 * correct / (correct + wrong), 1) if (correct + wrong) else 0
            st.progress(correct / total_q, text=f"Accuracy on attempted: {acc}%")

            st.markdown("#### Review & explanations")
            for i, q in enumerate(st.session_state.test_q):
                ans = answers[i]
                right = q["options"][q["answer"]]
                if ans is None:
                    st.warning(f"Q{i+1} (skipped) — Answer: **{right}**")
                elif q["options"].index(ans) == q["answer"]:
                    st.success(f"Q{i+1} ✅ Correct — {right}")
                else:
                    st.error(f"Q{i+1} ❌ You: {ans} · Answer: **{right}**")
                st.caption(q["exp"])

# ----------------------------------------------------------------------------
# TAB 5 — Analysis
# ----------------------------------------------------------------------------
with tabs[4]:
    st.subheader("Pattern & performance analysis")

    # A. Question bank pattern
    st.markdown("#### 📌 Question-bank pattern (what the exam emphasises)")
    qdf = pd.DataFrame(questions)
    left, right = st.columns(2)
    with left:
        st.caption("Questions per subject")
        st.bar_chart(qdf["subject"].value_counts(), height=280)
    with right:
        st.caption("Difficulty distribution")
        st.bar_chart(qdf["difficulty"].value_counts(), height=280)

    colx, coly = st.columns(2)
    with colx:
        st.caption("PYQ vs Practice mix")
        st.bar_chart(qdf["tag"].value_counts(), height=240)
    with coly:
        st.caption("Most-tested topics (top 12)")
        st.bar_chart(qdf["topic"].value_counts().head(12), height=240)

    st.divider()

    # B. Your performance
    st.markdown("#### 🧠 Your test performance over time")
    hist = st.session_state.progress["test_history"]
    if not hist:
        st.info("No tests yet. Take a mock in the 📝 Mock Test tab and your analytics will appear here.")
    else:
        hdf = pd.DataFrame(hist)
        hdf["pct"] = (hdf["score"] / hdf["max_score"] * 100).round(1)
        m1, m2, m3 = st.columns(3)
        m1.metric("Tests taken", len(hdf))
        m2.metric("Best score %", f"{hdf['pct'].max():.0f}%")
        m3.metric("Avg score %", f"{hdf['pct'].mean():.0f}%")

        st.caption("Score % trend (chronological)")
        st.line_chart(hdf.set_index("date")["pct"], height=280)

        # subject-wise weakness
        st.caption("Subject-wise accuracy across all your tests")
        agg = {}
        for rec in hist:
            for s, v in rec["subjects"].items():
                a = agg.setdefault(s, {"c": 0, "w": 0, "s": 0})
                a["c"] += v["c"]; a["w"] += v["w"]; a["s"] += v["s"]
        arows = []
        for s, v in agg.items():
            att = v["c"] + v["w"]
            arows.append({
                "Subject": s,
                "Attempted": att,
                "Accuracy %": round(100 * v["c"] / att, 1) if att else 0,
            })
        adf = pd.DataFrame(arows).sort_values("Accuracy %")
        st.bar_chart(adf.set_index("Subject")["Accuracy %"], height=300)

        weakest = adf.iloc[0]["Subject"] if len(adf) else None
        if weakest:
            st.warning(f"🎯 Focus area: your weakest subject so far is **{weakest}**. Revise it and re-test.")

        with st.expander("See full test history"):
            st.dataframe(
                hdf[["date", "scope", "total", "correct", "wrong", "skipped", "score", "pct"]],
                use_container_width=True,
            )

        if st.button("🗑️ Clear test history"):
            st.session_state.progress["test_history"] = []
            save_progress(st.session_state.progress)
            st.rerun()

# ----------------------------------------------------------------------------
# TAB 6 — GK Zone
# ----------------------------------------------------------------------------
with tabs[5]:
    st.subheader("🌐 GK Zone — daily static & current affairs boosters")

    st.markdown("#### 🎲 Random GK flashcard")
    if st.button("Show me a fact / question"):
        st.session_state.gk = random.choice(questions)
    if "gk" in st.session_state:
        g = st.session_state.gk
        st.markdown(f"**[{g['subject']} · {g['topic']}]**")
        st.markdown(g["q"].replace("\n", "  \n"))
        with st.expander("Reveal answer"):
            st.success(g["options"][g["answer"]])
            st.caption(g["exp"])

    st.divider()
    st.markdown("#### 📎 Static GK quick-reference")
    gk_static = {
        "National Symbols": "National animal: Tiger · Bird: Peacock · Flower: Lotus · Tree: Banyan · Aquatic animal: River Dolphin · Fruit: Mango.",
        "Constitutional borrowings": "FRs → USA · DPSP → Ireland · Cabinet govt → UK · Emergency → Germany · Concurrent list → Australia · Directive principles → Ireland/Spain.",
        "First in India": "First President: Rajendra Prasad · First PM: Nehru · First woman President: Pratibha Patil · First CJI: H.J. Kania.",
        "Important days": "Jan 26 Republic Day · Aug 15 Independence · Jun 5 Environment Day · Oct 2 Gandhi Jayanti · Dec 10 Human Rights Day.",
        "Superlatives (India)": "Longest river: Ganga · Highest peak: K2/Kanchenjunga · Largest state (area): Rajasthan · Largest lake: Vembanad · Wettest place: Mawsynram.",
        "Global HQs": "UN → New York · WHO → Geneva · IMF & World Bank → Washington DC · WTO → Geneva · Interpol → Lyon · ISA → Gurugram.",
    }
    for k, v in gk_static.items():
        with st.expander(k):
            st.write(v)

    st.divider()
    st.markdown("#### 📰 Current affairs habit tracker")
    st.caption("Tick your daily sources — consistency compounds.")
    today = date.today().isoformat()
    ca_key = f"ca_{today}"
    st.session_state.progress.setdefault("ca_log", {})
    log = st.session_state.progress["ca_log"].get(today, {})
    sources = ["The Hindu / Indian Express", "Monthly CA magazine", "PIB / PRS", "Revision of yesterday's notes"]
    changed = False
    for s in sources:
        val = st.checkbox(s, value=log.get(s, False), key=f"{ca_key}_{s}")
        if val != log.get(s, False):
            log[s] = val
            changed = True
    if changed:
        st.session_state.progress["ca_log"][today] = log
        save_progress(st.session_state.progress)
    done_ca = sum(1 for v in log.values() if v)
    st.progress(done_ca / len(sources), text=f"Today's current-affairs routine: {done_ca}/{len(sources)}")

st.divider()
st.caption("Built for COOLIE · UPSC Prelims 2027 · Progress auto-saves to data/progress.json. Keep showing up. 🚀")
