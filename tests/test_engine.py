import json
import unittest
from pathlib import Path

from signal_engine import classify, digest, store

EX = Path(__file__).resolve().parent.parent / "examples"
CONFIG = json.loads((EX / "config.json").read_text())


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.db = store.connect(":memory:")
        self.posts = store.read_posts(EX / "posts.csv")
        self.counts = store.add_posts(self.db, self.posts, CONFIG)
        classify.classify_new(self.db, CONFIG)

    def test_off_topic_post_is_ignored_even_with_high_engagement(self):
        self.assertEqual(self.counts, (8, 7, 7))

    def test_same_posts_are_not_added_twice(self):
        self.assertEqual(store.add_posts(self.db, self.posts, CONFIG)[2], 0)

    def test_buyer_ranks_above_louder_complaint(self):
        ids = [r["id"] for r in digest.top_signals(self.db)]
        self.assertLess(ids.index("p1"), ids.index("p2"))

    def test_reported_posts_do_not_repeat(self):
        digest.mark_reported(self.db, digest.top_signals(self.db))
        self.assertEqual(digest.top_signals(self.db), [])

    def test_usernames_are_not_stored(self):
        dump = "\n".join(self.db.iterdump())
        self.assertNotIn("user_a", dump)

    def test_incomplete_model_reply_is_refused(self):
        with self.assertRaises(ValueError):
            classify.parse_reply('[{"index":0,"relevance":90,"intent":"A"}]', 2)

    def test_unknown_intent_is_refused(self):
        with self.assertRaises(ValueError):
            classify.parse_reply('[{"index":0,"relevance":90,"intent":"Z"}]', 1)


if __name__ == "__main__":
    unittest.main()
