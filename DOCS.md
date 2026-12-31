# The Field Notebook — Docs

Step-by-step guides for people who build with AI. Each one is a single HTML file on cream,
ruled notebook paper with handwritten notes and dark code blocks.

**Live index:** [`index.html`](index.html): the front page.

---

## What's in here

34 entries, written May to July 2026 and kept in month folders. The front page lists them in
the order a new reader needs them, so start there.

- **May:** GitHub basics. Saving work, undoing mistakes, and working with other people.
- **June:** building with Claude and Gemini. Asking well, design, putting AI in an app, and cost.
- **July:** putting the app online, keeping it safe, and letting it take action.

```
.
├── index.html          ← landing page: who it's for, where to start, all guides in reading order
├── DOCS.md             ← this file
├── SKILL.md            ← the scheduled-task brief that generates these
├── 2026-05/            ← 6 entries
├── 2026-06/            ← 23 entries
└── 2026-07/            ← 5 entries
```

## Folder convention

Entries live in `YYYY-MM/` folders by their **internal publish date** (not file mtime).
`github-tips-for-beginners.html` carries an internal date of 2026-05-19, so it sits in
`2026-05/` even though its filename has no date.

Filenames are `kebab-slug-YYYY-MM-DD.html`. The single legacy exception
(`github-tips-for-beginners.html`, the origin entry) keeps its original name.

## The catalog

### July 2026: online, safe, and taking action

| Vol. | Date | Guide | What it does |
|---|---|---|---|
| 36 | 07-08 | [Let the AI Do Things](2026-07/when-the-model-gets-a-verb-tool-use-2026-07-08.html) | The AI asks for an action and your code runs it. Lookups happen on their own. Refunds wait for your tap. |
| 35 | 07-07 | [Keep Every Version of Your Prompt](2026-07/the-prompt-is-the-product-version-your-prompt-2026-07-07.html) | One set of instructions, the prompt, runs your whole app. Ten steps to keep old versions, test a change, and roll back fast. |
| 34 | 07-06 | [The Answer You Never See](2026-07/the-answer-you-never-see-observability-2026-07-06.html) | Your live app is answering people and you aren't reading any of it. Ten steps to watch it, then fix its worst reply. |
| 33 | 07-05 | [The First Weird Input](2026-07/the-first-weird-input-prompt-injection-2026-07-05.html) | Someone will type “ignore your instructions” within a day. Ten steps to keep the app on task, and a demo bot to attack. |
| 32 | 07-01 | [Put Your App Online](2026-07/ship-it-to-the-world-deploy-your-ai-app-2026-07-01.html) | Ten steps to get your AI app online without leaking the key or waking up to a $900 bill. |

### June 2026: building with Claude and Gemini

| Vol. | Date | Guide | What it does |
|---|---|---|---|
| 31 | 06-30 | [Pick Your Colors and Type First](2026-06/ship-the-tokens-first-design-systems-2026-06-30.html) | Settle the colors, type, and spacing before the AI builds anything. Designers call those tokens. Drag the knob below to see why. |
| 30 | 06-29 | [Pay Less for Repeated Prompts](2026-06/the-90-percent-off-dial-prompt-caching-2026-06-29.html) | Your app sends the same long instructions with every question. Mark them once and the repeats cost about a tenth. Flip the ledger to watch the bill drop. |
| 29 | 06-28 | [Show the AI a Picture](2026-06/show-the-model-a-picture-multimodal-2026-06-28.html) | Attach a screenshot and get back a list of what's wrong with it. Hover one in the demo to see what the AI saw. |
| 28 | 06-27 | [Show Your Work](2026-06/show-your-work-extended-thinking-2026-06-27.html) | Claude thinks before it replies. Ten steps to see that work, set how hard it tries, and turn it down when the task is easy. |
| 27 | 06-27 | [How Claude and Gemini Design](2026-06/same-prompt-two-souls-claude-vs-gemini-design-2026-06-27.html) | They treat the same screen differently. Ten tips for telling them apart and steering either one. |
| 26 | 06-26 | [Let the AI Look Things Up](2026-06/retrieval-without-the-hype-2026-06-26.html) | Your AI checks your own documents before it answers. People call this RAG. Nine steps to set it up. |
| 25 | 06-25 | [The Two Dials](2026-06/cost-and-latency-two-dials-2026-06-25.html) | What each AI call costs, how long it makes people wait, and ten ways to turn both down. |
| 24 | 06-24 | [Grade It Before They Do](2026-06/grade-it-before-they-do-evals-2026-06-24.html) | Ten steps for testing your AI feature before users do: example questions, a grader, a passing score, and a stop on bad releases. |
| 23 | 06-23 | [Get Answers Your App Can Use](2026-06/make-the-model-hand-you-json-2026-06-23.html) | An AI answers in paragraphs and your app needs tidy data. Ten steps to get it, for Claude and Gemini. |
| 22 | 06-23 | [Show the Answer as It's Written](2026-06/make-it-feel-alive-streaming-2026-06-23.html) | Nine steps for streaming Claude or Gemini into the page word by word, so nobody stares at a spinner. |
| 21 | 06-22 | [Borrow a Site's Design](2026-06/steal-a-sites-soul-2026-06-22.html) | Pull the colors, type, and spacing out of a live site first, then let the agent build. Structure is fair game. Copy isn't. |
| 20 | 06-21 | [The Texture Layer](2026-06/texture-layer-2026-06-21.html) | Six paste-in CSS effects for an AI-built page that looks a little too clean. |
| 19 | 06-19 | [Connect an AI to Your Tools](2026-06/give-the-agent-hands-mcp-2026-06-19.html) | MCP is a standard plug between an AI and your tools. Eleven steps for connecting real ones, plus the safety rules I use. |
| 18 | 06-18 | [The Prompt That Stops Guessing](2026-06/the-prompt-that-stops-guessing-2026-06-18.html) | I read 874 of my own Cursor prompts. The ones that worked said the limits first. Here are eight habits from that pile. |
| 17 | 06-17 | [Build Your First AI App](2026-06/build-an-ai-app-2026-06-17.html) | Nine steps from a one-line idea to an app that works, for people who don't write code for a living. |
| 16 | 06-09 | [Clean Up a Page for Your AI](2026-06/devtools-context-extractor-2026-06-09.html) | Nine snippets to paste into Chrome's console. They shrink a live page to something small your AI can rebuild from. |
| 15 | 06-08 | [Run Several Agents at Once](2026-06/fan-out-fleet-2026-06-08.html) | An agent is an AI that does the work itself. How I went from running one at a time to directing several, and how I decide when it's worth it. |
| 14 | 06-07 | [The Token Trap](2026-06/token-trap-2026-06-07.html) | Tokens are the bits of text an AI reads and bills you for. Three browser snippets cut a page from 50,000 of them to about 3,000. |
| 13 | 06-05 | [Context Before Code](2026-06/context-driven-development-2026-06-05.html) | Nine ways to brief an AI so it builds the right thing the first time. From five months of session logs. |
| 12 | 06-03 | [Let the AI Lay Out the Page](2026-06/model-driven-frontend-2026-06-03.html) | The AI picks what goes on the page and writes a short plan. Your own components draw it. Nine steps, start to finish. |
| 11 | 06-02 | [Get Past Claude's Default Look](2026-06/claude-design-partner-2026-06-02.html) | Twelve tips for getting Claude past the design it gives everyone. |
| 10 | 06-01 | [The Agent Loop](2026-06/the-agent-loop-2026-06-01.html) | An agent is a loop: the AI asks for something, your code does it, and around it goes. Build one in Python, starting from a single call. |
| 09 | 06-01 | [Turn One Sentence Into a Website](2026-06/building-with-ai-field-notes-2026-06-01.html) | Ten steps with Claude and Gemini, from the first sentence to keeping the site working after launch. |

### May 2026: GitHub basics

| Vol. | Date | Guide | What it does |
|---|---|---|---|
| 08 | 05-31 | [The Collaboration Loop](2026-05/github-collaboration-loop-2026-05-31.html) | Send your first fix to someone else's project: copy it, change it, get it reviewed, and stay up to date. Eleven steps, every command checked. |
| 07 | 05-30 | [The GitHub Undo Book](2026-05/github-undo-book-2026-05-30.html) | Twelve panics every Git beginner hits, and the calm fix for each. Git almost never throws your work away, so most of them are one command from fixed. |
| 06 | 05-29 | [GitHub Shortcuts](2026-05/github-power-moves-2026-05-29.html) | Thirteen time-savers: keyboard keys, web addresses you can edit, and small commands to paste in. |
| 03 | 05-28 | [GitHub Field Notebook](2026-05/github-field-notebook-2026-05-28.html) | Twelve everyday GitHub habits, with the exact commands, for people who live in Claude Code and don't write code for a living. |
| 02 | 05-20 | [The GitHub Handbook](2026-05/github-handbook-2026-05-20.html) | A beginner's walkthrough for people who build with AI. Set up a project, send in your first change, and get GitHub to run a chore for you. |
| 01 | 05-19 | [GitHub Tips for Beginners](2026-05/github-tips-for-beginners.html) | GitHub keeps every version of your project, so you can always go back. Ten tips for people who learned to build with Claude or Cursor first. |

> Vol. numbers are the author's own sequence and aren't perfectly contiguous — a couple
> of early drafts (Vol. 04–05) never shipped. The numbering is left as-is on purpose.

## House style

Every entry shares one design system so the collection reads as a single notebook:

- **Type** — Geist (display), Inter (body), Geist Mono (code), Caveat (handwritten accents).
- **Palette** — OKLCH cream paper, electric-blue accent, warm-red margin, sage / amber /
  violet washes. Defined as CSS custom properties in each file's `:root`.
- **Anatomy** — hole-punch row, title, one short subtitle, one line of facts, a contents
  card, numbered steps, dark code blocks, try-it and heads-up boxes, two or three
  handwritten notes, a one-page cheat sheet, and a signed footer.
- **Density rules** — one pill per index card, none in headings or lists. A pill/tag/badge holds exactly ONE word, number, or category (no
  dots, no phrases; split or demote to caption text instead). Index cards are 1–2 sentence
  teasers, never paragraphs. No code walls in hero sections. Label copy in plain words a
  non-developer understands.
- **Motion** — restrained; every animation respects `prefers-reduced-motion`.
- **Self-contained** — no build step, no external JS. Open the HTML and it runs. Fonts come
  from Google Fonts; badges from shields.io; everything else is inline.

## Voice

Open-notebook and casual — the four reference voices the brief points at: modular code
breakdowns (Ashi), high-energy frontend-plus-model prototyping (Bailey), daily LLM
experimentation diaries (Cal), and AI-engineer workflow in plain developer language (Dray).
Numbered steps and real commands.

**Plain words.** A title says what the reader gets: "Build Your First AI App", not a slogan.
No time promises ("in an afternoon"), no hype, no listicle hooks ("wish I knew on day one"),
no "moves", "vibes" or "slop". Explain a technical term the first time. The page's `<title>`,
description and link preview use the same title and subtitle as the page.
`scripts/check-clutter.py` fails on the common ones.

## Sign-off

The signature is **—Lupo**, with **"The Mess is the Method"** as a secondary motto.

- Byline on a guide: `—Lupo · Vol. N · date · minutes`. The motto is on the index and in the footer.
- Footer: `—Lupo` bold in the display font (Geist); motto lives in the adjacent small/meta line
- **Never set the signature in Caveat/cursive** (retired 2026-07-21). Caveat stays for
  margin scribbles and kickers only — not for Lupo's name.

> History: entries originally closed with "Still Human" (retired 2026-06-23), then a
> cursive "Lupo / The Mess is the Method" (cursive retired 2026-07-21).

## Adding an entry

1. Copy the most recent entry as a skeleton (it carries the current design system).
2. Save as `your-slug-YYYY-MM-DD.html` in the matching `YYYY-MM/` folder (create it if the
   month is new).
3. Set the title, a subtitle of 30 words or fewer, the byline (`Vol. N`, date, minutes)
   and the `← All guides` link to `../index.html`. Under the byline, say what the reader
   needs, what to read first and what it goes with, by title. A volume number means
   nothing to a new reader.
4. Sign off per the Sign-off section: `—Lupo` in the byline, the motto in the footer, motto in the `<title>`.
5. Add a card to `index.html`, in the chapter where a reader would need it, and bump that
   chapter's count and the total. Write the card in plain words: what it does for the reader,
   with no term they'd have to look up. Add the `demo` pill only if the page has one. `data-vol` and `data-date` sort the feed.
   Then fix the "Next" link at the end of the guide before it and the new one. Run
   `python3 scripts/check-catalog.py --write` and it tells you what's left.
6. Update the catalog table above.
7. Add the page to `reviewed` in `upkeep/facts.json`, with the day you checked its facts.

## Status

On GitHub since July 2026 and live on [GitHub Pages](https://builtbylupo.github.io/the-field-notebook/).
`index.html` is the entry point and this file is the contributor guide.

—Lupo · The Mess is the Method · 2026-07-21
