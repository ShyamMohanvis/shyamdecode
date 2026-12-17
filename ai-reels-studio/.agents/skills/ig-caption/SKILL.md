---
name: ig-caption
description: >-
  Write the Instagram caption - the line that survives the "... more" cut, the
  body, the single ask, the search terms and the three hashtags - and lint it
  before it goes out. Use when the user says "write the caption", "caption this",
  "what do I put in the description", has a reel or a carousel ready and needs
  the text, or asks about hashtags.
---

# ig-caption

One tool lives in this folder and it runs:

```bash
python3 caption.py caption.txt
python3 caption.py caption.txt --keywords "client proposals,agency pricing"
```

It prints the caption the way the feed prints it: the first 125 characters in a
box, everything else behind the tap. Read that box before you read anything
else you wrote.

## First, decide which job this caption has

This is the decision that ruins captions when it is skipped.

**Job A: the video already hooked them.** A Reel carries its own hook in the
first two seconds, spoken and on screen. The caption is not a second hook and
competing with the video is how you lose both. Its job is the ask, the context
that makes the ask make sense, and the words people search.

**Job B: the caption is the content.** A photo, a single image, a carousel
cover that opens a loop. Here line one is the hook and it works exactly like a
Reel hook: concrete, short, and cut off at a cliff rather than mid-clause.

Ask which one you are writing. If the user has a Reel with a strong hook,
write A and say why.

## The shape

```
Line 1      125 characters of visible space. Job A: the ask, plainly.
            Job B: the hook.
            Never a greeting, never a hashtag, never an emoji as the first
            character.
Body        short paragraphs, one line of white space between each. Two to six
            of them. This is where the search terms live.
The ask     one. Comment a keyword, save it, or DM. One.
Hashtags    up to five, on their own line at the bottom, or none.
```

Limit is 2,200 characters and almost nothing needs 2,200. A caption that earns
the tap and then delivers 600 characters beats one that delivers 1,800.

## Hashtags, honestly

Hashtags are not a reach lever any more, and the platform has now said so with
a product change. **Instagram capped hashtags at five per post on 18 December
2025**, down from thirty, telling creators that "using fewer (up to 5) more
targeted hashtags, rather than many generic ones" performs better. Adam Mosseri
had already said in February 2025 that hashtags do not work to increase reach
and are a label, not a distribution lever.

So: up to five, specific, as topic labels. If the user has a block of twenty
saved in their notes app, that block is now dead weight and the linter will
fail it.

`#viral`, `#fyp`, `#explorepage`, `#foryou` describe nothing. Cut them.

## Search terms matter more than hashtags now

Instagram search reads the caption text. So the phrase the user wants to be
found for goes in the caption as a phrase a human would type, in a sentence
that reads normally. "Client proposals" as words in line three, not
"#clientproposals" in a block at the bottom.

Ask for two or three of those terms, then pass them to the linter:

```bash
python3 caption.py draft.txt --keywords "client proposals,agency pricing"
```

## Rules

- **No link in the caption.** Captions are not clickable. A URL in the body is
  dead text that says "I do not use this platform". Bio or DM.
- **One ask.** Two asks is the same as none. `caption.py` counts them.
- **The keyword ask needs a keyword people can type.** One word, no spaces, no
  emoji, and say it out loud in the video too. `Comment CONTRACT` works.
  `Comment "the contract guide"` does not.
- **Write the first comment separately** if there is a link. Say so in the
  receipt.
- **Emoji as punctuation, not decoration.** The linter flags anything over
  4 per 100 characters.
- **Alt text is worth 20 seconds.** For carousels and photos, write it. It is
  read by screen readers and by Instagram.

## The loop

1. Decide Job A or Job B and say which.
2. Draft it.
3. Run `/ig-human` on it. Captions are short, so slop is louder here than
   anywhere else in the pack.
4. Run `caption.py` with the user's search terms. Fix every FAIL. Decide on
   every WARN out loud rather than silently.
5. Print the copy-ready block, then the receipt:

```
CAPTION READY
job:        A - the reel carries the hook
visible:    118 of 125 characters used before the cut
ask:        one, comment CONTRACT
hashtags:   3
search:     "client proposals" in line 3, "agency pricing" in line 5
linter:     READY
```

Nothing is posted. The user pastes it.


---

## Competitor-Proven Caption Compression & Follow-Gate Conversion Rules

Verified directly from `@ezsnippet` (`6.0M` `DfzV0HZzLRU`, `7.7M` `Df9nGbWzwGP`), `@vaibhavsisinty` (`579K` `Df-G_TqARas` vs `40.4K` `DgKr8sbgmw5`), `@godofprompt` (`Dfvg0myIloE`), and `@shyam.decode` (`3,775` `Df-p6dOgp2K` vs `118–164` long-caption baseline):

1. **Above-the-Fold Compression (`<= 3–5 short lines` total on high-velocity Reels):**
   - Long numbered breakdown essays (`1️⃣..5️⃣` + multiple external URLs) push the DM keyword CTA below Instagram's `... more` fold and depress comments & completion.
   - Keep the outcome contrast (`line 1`, `<= 125 chars`) + exact DM CTA (`line 2–3`) visible *before* tapping `more`.
2. **Follow-Gated Zero-Friction DM CTA (Fixes Views-Without-Follows):**
   - Instead of plain `"Comment KEYWORD"`, pair **Follow + Comment**:
     - High-intent setup: `Follow karke comment karo "KEYWORD" — setup guide + prompt DM mein.` (`6.0M` pattern)
     - Maximum comment velocity on broad hooks: `Follow karo aur kuch bhi comment kar do, setup DM mein bhej dunga.` (`7.7M` pattern -> triggers massive emoji/one-word comments)
3. **Never Default High-Reach Posts to `"Link in bio"`:**
   - Verified `14.3x` reach penalty (`579K` with `Comment DRAMA` vs `40.4K` with `Link in bio` on the same account). Keep external URLs out of IG Reels bodies and deliver links via DM automation + Bio/Highlights.
4. **Hashtags:** Maintain strict `<= 5` relevant tags (`caption.py` enforced).
5. **No Markdown & No Setup Spoilers (Kallaway Rule):** Instagram prints `**bold**`, `` `code` ``, and `---` literally (`caption.py` now checks `MARKDOWN=FAIL`). Never paste raw CLI install commands (`npm install`, `ollama run`) inside comment-to-DM captions; tease the capability and deliver the command cleanly via DM (`DM SPOILER` check).
