# Substance

## What an expert learns

On Irish with a CRF tagger, the uncertainty-sampling gain reproduces (0.0266 corpus weighted F1, 5 of 5 seeds), and random short sentences recover a point estimate of only 0.147 of it, but with 5 seeds the short-arm interval (-0.0030 to 0.0108) is too wide to rule length in or out.

## Strongest objection

The short arm is not a length-matched control: it added sentences of 9.9 tokens on average against AL's 13.7, so it changes the sentence-length distribution by more than the 3-token limit the protocol set, and a low S could reflect sentences that are too short rather than length not mattering. Five seeds also left the half width at 0.0069, over the 0.006 floor.

## Auditor verdict

Accept. All 10 claims in claims.json resolve to their evidence pointers and appear on the built site, the primary result is stated as inconclusive with its interval and half width, and the strongest objection (the short arm is not length matched) is stated on the site, in FINDINGS.md and in the email. Not parked as thin: the reproduction gap (0.0266, 5 of 5 seeds) and the sealed extension both ran locally, were validated 23 of 23 and matched on a clean rerun.
