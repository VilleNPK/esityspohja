# deck.json reference

## Top level

```json
{
  "title": "Browser tab title",
  "lang": "en",
  "autoplaySeconds": 25,
  "brand": {
    "name": "Shown top left when there is no logo",
    "tagline": "Optional short line next to the name",
    "logo": "logo.svg",
    "font": "optional CSS font-family value",
    "colors": {"bg": "#101418", "surface": "#1a2027", "line": "#3a4552", "text": "#f1f4f7",
               "muted": "#aab6c2", "accent": "#f2b441", "accentInk": "#1a1300", "accent2": "#7cc4ff"}
  },
  "chapters": ["Chapter one", "Chapter two"],
  "sources": [{"title": "Source name", "url": "https://example.com", "note": "what it supports"}],
  "slides": []
}
```

`brand.logo`, `brand.font`, `brand.colors`, `autoplaySeconds` and `sources` are optional. Any colour
left out keeps its default. `accentInk` is the text colour on top of `accent`. A light theme works
too, as long as the contrast check passes.

## Every slide

| Field | Required | Meaning |
| --- | --- | --- |
| `layout` | yes | One of the nine layouts below |
| `chapter` | yes | Index into `chapters`, starting from 0 |
| `title` | yes | Slide heading, max about 45 characters |
| `notes` | recommended | Presenter notes. A string or a list of paragraphs |
| `ask` | recommended | One question for the audience |

Length limits below keep a slide inside the 16:9 frame. They are guidance: `tools/check.py`
gives the real answer.

## Layouts

### cover
Opening slide. `kicker` (required, max 45 chars), `title` (max 35 chars, wraps to three lines),
`lead` (max 110 chars), `footnote`, `image` + `imageAlt` (optional, 3:2 works best).

### statement
`lead` (max 140 chars), `columns`: 2 or 3 items of `{title, text}` (text max 120 chars),
`cards`: up to 3 items of `{title, text}` (text max 110 chars). All three parts are optional.

### cards
`lead`, `cards` (required): up to 6 items of `{title, text, details}`. Title max 28 chars, text max
90 chars. `details` is optional: a list of `[label, description]` pairs shown in a dialog when the
card is clicked.

### compare
All parts optional. `points`: up to 3 `{title, text}`. `example`: `{label, text}`.
`bars`: `{label, target, rows: [{name, value, highlight}]}` with 2 to 4 rows, `target` draws a dashed
marker. `table`: `{head: [...], rows: [[...]]}` with up to 3 body rows and 4 columns.
`footnote`: say where the numbers come from.

### flow
`lead`, `steps` (required): 3 to 5 items of `{title, text, link}`. `link` is a short label shown on
the arrow that leads into the step. Text max 70 chars.

### logos
`lead`, `items` (required): up to 6 items of `{asset, alt, dark}`. Tiles are white. Set
`"dark": true` for a logo that is drawn in white.

### gallery
`tabs` (required): 1 to 3 items of `{label, items: [{asset, caption}]}`, up to 16 pictures per tab
in a 4 x 4 grid. Tab buttons are shown only when there is more than one tab. Caption max 30 chars.

### image
`lead`, `image` (required) + `imageAlt`, `caption`. For one diagram, photo or screenshot.

### steps
Closing slide. `lead` (max 120 chars), `steps` (required): up to 3 items of `{title, text}` (title
max 35 chars, text max 170 chars), `highlight`: `{label, text}`, `contact`: one line of contact details.
