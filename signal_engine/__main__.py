import argparse
import json
from pathlib import Path

from . import classify, digest, store


def main():
    p = argparse.ArgumentParser(prog="signal_engine", description=__doc__)
    p.add_argument("posts", help="CSV or JSON export of posts")
    p.add_argument("--config", required=True)
    p.add_argument("--db", default="signals.db")
    p.add_argument("--out", default="digest.md")
    p.add_argument("--engine", choices=["offline", "claude"], default="offline")
    p.add_argument("--top", type=int, default=10)
    a = p.parse_args()

    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    db = store.connect(a.db)
    checked, matched, new = store.add_posts(db, store.read_posts(a.posts), config)
    scored = classify.classify_new(db, config, a.engine)
    rows = digest.top_signals(db, a.top)
    themes = digest.theme_scores(db, seo_topics=config.get("seo_topics", []))
    Path(a.out).write_text(digest.write_digest(rows, themes), encoding="utf-8")
    digest.mark_reported(db, rows)  # only after the digest is safely on disk
    print(f"checked {checked} | matched {matched} | new {new} | scored {scored} | "
          f"in digest {len(rows)} -> {a.out}")


if __name__ == "__main__":
    main()
