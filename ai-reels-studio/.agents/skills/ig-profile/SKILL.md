---
name: ig-profile
description: >-
  Score an Instagram profile out of 100 against a 12-part rubric and rewrite
  the parts that lose points - name field, bio, link, highlights, pinned three,
  grid. Use when the user says "optimize my profile", "fix my bio", "score my
  Instagram", "why don't people follow me", or pastes their profile and asks how
  it reads.
---

# ig-profile

Almost everybody optimises the wrong thing here. The profile is not a
storefront people browse. It is a **decision screen**, arrived at from one
reel, and it gets about three seconds to answer one question: is there more of
that here, and is it for me.

## Input

Ask the user to paste or screenshot: the name field, the handle, the bio, what
the link points to, the highlight names, what is pinned, and the first nine
grid covers. A screenshot of the top of the profile plus the first two grid
rows is enough for a first pass.

Do not log into Instagram on their behalf.

## Score it

Read `rubric.json` in this folder. Twelve items, 100 points, each with what
full marks looks like and how it usually fails. Score every item, show the
table, give the total. Be honest. Most profiles land in the 30s and 40s on the
first pass and a generous score is useless.

```
PROFILE SCORE  38/100

  name field       2/12   name only, no words anyone searches
  bio first line   3/12   three nouns and a coffee emoji
  pinned three     0/10   nothing pinned
  highlights       2/8    "Random", "Life", "2023"
  grid legibility  4/8    six of nine covers are a face mid-sentence
  ...
```

## Then rewrite, in this order

Fix in descending order of points lost. Do not rewrite everything at once, the
user has to actually go and change each of these.

**1. The name field (30 characters).** The bold line under the photo, not the
handle. This is the field Instagram search matches against, and most accounts
put a name in it and nothing else. Format that works:
`{Name} | {what you do, in searched words}`. Give three options.

**2. Bio line one.** Who this is for and what changes. Not a job title, not adjectives, not a pipe-separated list of identities. Use the **4-Line Kallaway Authority Pattern** when appropriate: `(1) Outcome for target avatar` → `(2) Quantitative proof or cadence promise` → `(3) Flagship project / sister brand` → `(4) Single downward arrow CTA (👇🏻)` matching the unified bio link.

**3. The pinned three.** Three slots, three different jobs: top proven outlier or external authority proof (`techplusgadgets` pins National Creator Award + 14.6M flagship), a `"Start Here / Free Resources"` carousel or explainer (`godofprompt` pins 3 high-contrast 3:4 carousels: `START HERE` / `ALL-IN-ONE` / `NEW`), and the flagship workflow reel (`ezsnippet` pins 7.7M & 6.0M DM-funnel reels). Never leave slots empty—only 1 pin wastes two-thirds of the above-the-fold conversion shelf.

**4. Highlights.** Four to six utility-first highlights structured as a funnel: `Start Here`, `Free Prompts` / `LinkInBio`, `AI Tools` / `Guides`, `Results` / `Builds` (modeled on `godofprompt`, `ezsnippet`, and `tech_iela`). Avoid zero-highlight bars or stale random travel dumps at the front.

**5. The link.** One clear destination that matches what the bio just promised (e.g., `rundown.ai`, `techiela.tech`, `beebom.bio`). Never promise an unavailable link or scatter 5 competing URLs without a hub.

**6. Grid covers (3:4 Center-Crop Safe Rule).** First nine covers are checked at **3:4 profile grid crop** (`X = 90..990`, `Y = 300..1580` on a `1080x1920` Reel canvas—Instagram slices top ~240px and bottom ~240px in the main grid). Never put a system badge (e.g. `UNVERIFIED`), wall of UI text, or edge-touching typography on Frame 0. Use 3–6 centered high-contrast words inside the 3:4 safe box.

## Output

Score table, then the rewrites as copy-ready blocks in fix-first order, each
run through `/ig-human`. Re-score at the end and show the delta honestly. If
the rewrite reaches 84 and not 98, say 84, and say what the rest needs, which
is usually a grid, a story habit and a pinned post that does not exist yet.
None of that is a rewrite.

Nothing is saved to Instagram by this skill. The user edits each field.
