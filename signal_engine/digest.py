"""Rank signals, group them into themes and write a short daily digest."""
import math
import re

from .classify import INTENTS

# Engagement alone would rank a loud rant above someone ready to buy.
INTENT_BONUS = {"A": 30, "B": 20, "E": 15, "D": 8, "C": 3, "F": 0}


def rank_score(row):
    return row["relevance"] + INTENT_BONUS.get(row["intent"], 0)


def top_signals(db, limit=10, min_relevance=60):
    rows = db.execute("SELECT * FROM signals WHERE status='new' AND intent != 'N'"
                      " AND relevance >= ?", (min_relevance,)).fetchall()
    return sorted(rows, key=lambda r: (-rank_score(r), -r["comments"], r["id"]))[:limit]


def theme_scores(db, min_relevance=35, seo_topics=(), seo_boost=0.25):
    """Score topics by relevance squared times log engagement. Comments count double."""
    themes = {}
    rows = db.execute("SELECT * FROM signals WHERE intent != 'N' AND relevance >= ?",
                      (min_relevance,)).fetchall()
    for r in rows:
        weight = (r["relevance"] / 100) ** 2 * math.log2(2 + max(0, r["upvotes"]) + 2 * r["comments"])
        theme = themes.setdefault(r["topic"], {"score": 0.0, "posts": 0})
        theme["score"] += weight
        theme["posts"] += 1
    boosted = {t.lower() for t in seo_topics}
    for topic, theme in themes.items():
        if topic.lower() in boosted:
            theme["score"] *= 1 + seo_boost
    return sorted(themes.items(), key=lambda kv: (-kv[1]["score"], kv[0]))


def one_line(text):
    """Posts are written by strangers. Keep them from adding links or headings to the digest."""
    return re.sub(r"([\\`*_\[\]<>#])", r"\\\1", " ".join(str(text or "").split()))


def web_link(url):
    return url if re.fullmatch(r"https?://[^\s<>]+", url or "") else "(no web link)"


def write_digest(rows, themes):
    lines = ["# Signal digest", "", "## Conversations to act on", ""]
    if not rows:
        lines += ["No new conversations passed the relevance bar.", ""]
    for i, r in enumerate(rows, 1):
        lines += [f"{i}. **{one_line(r['title'])}**",
                  f"   {one_line(r['source'])}, {r['comments']} comments, {INTENTS[r['intent']]}, "
                  f"relevance {r['relevance']}",
                  f"   {one_line(r['reason'])}", f"   {web_link(r['url'])}", ""]
    lines += ["## Topics to write about", ""]
    for topic, theme in themes[:5]:
        lines.append(f"- {one_line(topic)}: score {theme['score']:.1f} from {theme['posts']} posts")
    return "\n".join(lines) + "\n"


def mark_reported(db, rows):
    db.executemany("UPDATE signals SET status='reported' WHERE id=?", [(r["id"],) for r in rows])
    db.commit()
