# Social Signal Engine

Find the people asking for what you sell, and the topics worth writing about.

Marketing teams read forums by hand and mostly notice the loudest posts. This tool reads an export of posts, scores each one for buying intent, and writes a short daily digest. Someone asking for a recommendation ranks above a popular rant.

This is a generic version of a tool I built for daily use on an in-house marketing team. All sample data is made up.

## What it does

1. Keeps posts that mention your topics, customer problems, or competitors.
2. Labels each post: shopping now, has a problem, competitor, market intel, discussion, content idea, or not relevant.
3. Ranks posts by relevance plus buying intent.
4. Groups posts into topics and scores what to write about next.
5. Remembers what it has reported, so each digest is new.

## Try it

You need Python 3.10 or later. The offline mode needs no account and no key.

```bash
python3 -m signal_engine examples/posts.csv --config examples/config.json
```

```
1. **Which app do you use for time tracking?**
   r/example_freelance, 45 comments, shopping now, relevance 95
```

For better labels, use Claude:

```bash
pip install -r requirements-claude.txt
export ANTHROPIC_API_KEY=your-key
python3 -m signal_engine examples/posts.csv --config examples/config.json --engine claude
```

## Use it for your business

Edit `examples/config.json`: your business, audience, topics, customer problems, and competitors. No code changes are needed.

Bring posts as CSV or JSON with these columns: `id, source, title, body, url, author, upvotes, comments, posted_at`. Follow the terms of the site the posts come from.

## Choices I made

- **Intent beats volume.** Ready buyers get a 30-point bonus. A high comment count alone gets none.
- **Comments count double** in topic scores, because discussion says more than votes.
- **Usernames are never stored.** The tool ignores the author column.
- **Bad model replies stop the run.** A missing or invalid score is never filled in with a guess.

## Limits

- It does not collect posts. You bring an export.
- Offline labels use simple phrase rules and will miss nuance.

## Tests

```bash
python3 -m unittest discover -s tests
```
