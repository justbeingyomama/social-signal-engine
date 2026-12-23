"""Load posts from a CSV or JSON export and keep them in one SQLite file."""
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS signals (
  id TEXT PRIMARY KEY, source TEXT, title TEXT, body TEXT, url TEXT,
  author_hash TEXT, upvotes INTEGER, comments INTEGER, posted_at TEXT,
  keywords TEXT, relevance INTEGER, intent TEXT, topic TEXT, reason TEXT,
  status TEXT DEFAULT 'new'
)"""


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute(SCHEMA)
    return db


def read_posts(path):
    path = Path(path)
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def match_keywords(text, keywords):
    lower = text.lower()
    return [k for k in dict.fromkeys(keywords) if k.lower() in lower]


def _int(value):
    try:
        return int(float(value or 0))
    except ValueError:
        return 0


def add_posts(db, posts, config):
    """Store posts that mention a tracked phrase. Returns (checked, matched, new)."""
    keywords = config["topics"] + config["pain_points"] + config["competitors"]
    matched = new = 0
    for post in posts:
        title, body = post.get("title") or "", post.get("body") or ""
        hits = match_keywords(f"{title}\n{body}", keywords)
        if not hits:
            continue
        matched += 1
        post_id = post.get("id") or hashlib.sha256((title + body).encode()).hexdigest()[:16]
        author = post.get("author") or ""
        cur = db.execute(
            "INSERT OR IGNORE INTO signals (id, source, title, body, url, author_hash,"
            " upvotes, comments, posted_at, keywords) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (str(post_id), post.get("source") or "", title, body, post.get("url") or "",
             # Usernames are never stored, only a one-way hash.
             hashlib.sha256(author.encode()).hexdigest()[:16] if author else "",
             _int(post.get("upvotes")), _int(post.get("comments")),
             post.get("posted_at") or "", json.dumps(hits)))
        new += cur.rowcount
    db.commit()
    return len(posts), matched, new
