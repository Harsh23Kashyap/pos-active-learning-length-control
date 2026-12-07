# UI spec: which Irish sentences to label first

## Audience and job

A linguist or NLP researcher who knows what part-of-speech tagging is and has two minutes. Job: see what the paper asked, how close the reimplementation came on Irish, what the short-sentence test found and why it is inconclusive, then open one seed's run, compare two selection strategies and take away a checked export.

## Direction from the research object

The object is an annotated treebank: a sentence with a universal POS tag written under each word, as in an interlinear gloss. The page reads like a page of a field linguist's gloss sheet: warm paper, iron-gall ink indigo, words set in a serif with their tags in small sans caps-free labels under them. Richness goes into two places only: the tag strip under one real training sentence, and the learning-curve chart.

## Type pairing

Charter (system serif stack: Charter, Iowan Old Style, Georgia) for headings and the gloss words; the system UI sans for body, labels and numbers, with tabular figures. No web fonts, so nothing is fetched. Sizes: 15, 17, 20, 26, 36 px steps in rem; weights 400 and 600 only.

## Palette and contrast

Light: paper #f7f5f0, raised #fffdf8, ink #1d1f2a, muted #4f5361, accent indigo #242855, extension rust #9a3f12, random grey #666b76, hairline #d9d4c8. Dark: #15161d, raised #1d1f28, text #ebe8e1, muted #b2b5bf, accent #b4baf2, rust #eba57a, grey #a3a8b2. Every pair is declared in palette.json and checked by `prt contrast` (text 4.5:1, large text and lines 3:1).

## Spacing

4 px grid; section gap 48, block gap 24, inside-group gap 8 to 12. Measure capped at 68ch for prose; the application panel uses the full content width (min(1120px, 100%)).

## Layout archetype

Interlinear gloss sheet: single reading column with a left marginal label for each section (stacks above at narrow widths), then one wide application panel. Disclosures for method, evidence, limits and sources.

## Signature visualisation

The tag strip: a real sentence from the UD_Irish-IDT training split ("Bhí an fear ag an doras.", CC BY-SA 3.0) with its UPOS tag under each word. It explains in one glance what one labelled sentence costs: every token is one tag an annotator writes.

## Control states

Select and button: 44 px minimum, 2 px indigo focus outline offset 2 px, hover is a raised surface step, pressed is a 1 px inset, disabled at 55% opacity with not-allowed cursor. Loading uses `aria-busy`, errors show a sentence and a Retry button.

## Motion

One user-started replay that draws the selected seed's rounds 0 to 8 at 450 ms per round, then stops. Pausable, pauses on hidden tabs, and hidden under reduced motion, where the full curve shows at once. No other motion.

## Copy tone

Plain, specific, numbers with denominators; the inconclusive verdict is stated as inconclusive; every claim sits under a heading that names its setting (paper, our reproduction, our extension).

## References used

1. Universal Dependencies treebank pages: the word-over-tag layout of the signature strip.
2. Interlinear glossed text conventions (Leipzig Glossing Rules): tags set smaller than the word, aligned per token.
3. Unslop by Damir Sokolovsky (CC BY 4.0): one accent, quiet chrome, sentence-case labels, one chart with neutral series and one highlight.
4. The /ui skill guidance on self-contained static sites: no web fonts, measured contrast, reduced motion path.
5. Tufte-style small multiples were considered and rejected: one chart with four series and a legend keeps the application to one view.

## What the application does

Select one of the 5 sealed test seeds, inspect its learning curve (corpus weighted F1 against labelled tokens) and the mean length of sentences each strategy added, pick two strategies to compare at round 8, and export the comparison as JSON with the data sha256 and claim ids. `tools/check_export.py` recomputes every exported value from the projected data and rejects any mismatch. The per-seed values come from results/eval-1/trajectories.jsonl, which passed the independent validation, and build/check_projection.py compares each projected field back to it.
