# Unslop review

Method: unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, every group checked against the built page. Screens looked at as images: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png (3 of the 3 allowed).

## Direction

- Product: a short study page and one comparison tool for a POS tagging training-set paper.
- Character: exact, unhurried, scholarly.
- World: a field linguist's gloss sheet, paper and iron-gall ink.
- Moments: the tag strip under a real Irish training sentence, and the learning-curve chart.
- Signature: the UPOS tag strip.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One accent (indigo ink) for AL and the primary action, rust only for the compared strategy B and the extension fact. Found nothing to fix.
- Type: headings at weight 600, no tracked uppercase labels. The tags in the strip are uppercase because UPOS tags are written that way. Numbers use tabular figures and one format (4 decimals for F1, thousands separators for tokens).
- Icons: none used, no emoji.
- Spacing: 4 px steps; sibling fact blocks share one padding.
- Copy: no greetings, exclamation marks or hype; buttons carry no trailing periods; every difference names what it is compared against.
- Components: one chart, two highlighted series and neutral others. Found on review: the two grey comparison series were both dashed and could not be told apart. Fixed: "Unseen forms first" is now dotted, "Short random" dashed, legend matched.
- Landing: the first screen has one primary action and no badge or social proof.
- Visuals and motion: no decorative image; the only motion is the user-started, finite replay, hidden under reduced motion.

## Enlarged text

- Tablet at 200%: reads cleanly, every section stacks to one column, the table and chart sit in scroll regions.
- Phone at 250%: the full-page screenshot is 30,943 px tall, so at viewing scale it could only be checked for layout. The QA overflow and narrow-column checks pass. Before the fix, long words in headings overflowed the page (465 px against 390); headings now wrap long words.

## Left as is

- Automatic hyphenation in body text (from the starter's base styles) splits some words at line ends on desktop. It is legible and keeps narrow columns even.
