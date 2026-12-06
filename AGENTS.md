# Instructions for agents

This repository is a presentation template. Your job, when asked for a presentation, is to write
one `decks/<slug>/deck.json` plus its assets. You do not write HTML or CSS.

## 1. Ask before you build

Ask the owner these in one message unless the request already answers them:

1. Audience: who watches, and what should convince them?
2. Language of the deck (`fi` or `en`).
3. Length: number of slides. Default is 7 to 9.
4. Ending: what should the audience do next?
5. Brand: name, tagline, logo file and colours, or the neutral default.
6. Source material: which files, links or facts may be used.

## 2. Content rules

- Use only facts from the owner's material or from sources you can cite. Never invent numbers,
  customers, quotes or references. If something is your own wording of a promise or a claim,
  list it in the pull request under "what is still open".
- Logos and photos: only files the owner supplied. Do not download brand assets.
- Do not name competitors unless the owner asks for it.
- One message per slide. The title states the point, not the topic.
- Every slide has `notes` (what the presenter says) and `ask` (one question to the audience).
- Never use the em dash character. The build rejects it. Use a comma or a full stop.
- All deck text lives in `deck.json`. Interface texts (buttons, dialogs) live in
  `template/strings/<lang>.json` with English keys. Do not hard-code text anywhere else.
- List the sources of facts and images in the top-level `sources` array.

## 3. How to build a deck

1. Copy the structure of `decks/esimerkki/deck.json`. Field reference and text length limits are
   in `docs/layouts.md`.
2. Put images in `decks/<slug>/assets/` and refer to them by file name. Prefer SVG or WebP and keep
   each file under 600 kB, because everything is inlined into one HTML file.
3. Build:

```bash
python3 tools/build.py decks/<slug>
```

4. Fix every `ERROR` line. Read the warnings.
5. If Playwright and Chrome are available, run the visual check and look at the screenshots:

```bash
python3 tools/check.py dist/<slug>.html shots
```

   A slide marked `OVERFLOW` has too much content: shorten the text or split the slide. Do not
   shrink fonts. If the check cannot run, say so in the pull request.

## 4. Changing the template itself

Only when the owner asks, or when a deck needs a layout that does not exist. Keep it generic:
no company names, logos or product-specific elements in `template/`. A new layout needs a
renderer in `engine.html`, its required fields in `LAYOUTS` in `tools/build.py`, a section in
`docs/layouts.md` and a slide in `decks/esimerkki/`. All sizes use `calc(var(--u)*N)` so that the
slide scales. Colours come only from the theme variables. No external dependencies, no network
requests from the built deck.

## 5. Delivery

- Work on a branch and open a pull request. The owner merges it. Do not merge.
- The pull request description states: what was done, how it was tested (build output, visual
  check or not, opened on a phone or not) and what is still open.
- Give the owner a ready-to-open link to the built deck. Give commands as complete copy-paste
  blocks.
- Colours must pass WCAG AA 4.5:1. The build enforces this for the theme. Dark theme is the default.
