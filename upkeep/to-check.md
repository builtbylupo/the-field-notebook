# Spotted, not checked yet

Things an agent noticed while editing the guides on December 30, 2026. Check each one against the official page before changing it, then delete the line. The steps are in [README.md](README.md).

- **Build an AI App in an Afternoon:** the route never sets `stream: true`, so nothing streams. With it set, the browser code also has to read the event format instead of printing raw text.
- **Make It Feel Alive:** the route doesn't pass the abort signal to the model, so pressing Stop may not stop the bill. The advice about Vercel's edge runtime looks dated.
- **Grade It Before They Do:** the phone picture adds up to 18 of 20, which should pass, but says blocked. One demo answer of about 50 words fails for being over 120.
- **The Two Dials:** the "~20×" price gap between Opus and Haiku looks too high. The Gemini 2.5 names are old.
- **Retrieval Without the Hype:** `text-embedding-004` looks retired. The "no keyword overlap" example shares the word "open" with its match.
- **The Collaboration Loop:** `gh repo sync` with a repo name updates only the fork on GitHub, and without one only the local copy. Moves 04 and 10 say it does both.
- **The Texture Layer:** the liquid glass move needs an `FxFilter` script the guide never links to. The blur demo shows 5 layers and the text says 8.
- **The Prompt Is the Product:** Vercel's site was out of reach from here, so confirm the `vercel env add` steps.
