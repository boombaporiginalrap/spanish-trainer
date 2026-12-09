# le/les audit

- `lines.json`: every distinct Spanish line containing le/les in the app (extracted from the live page by `dump.js` + `filt.py`), with its English and where it appears. `i` = line number.
- `verdicts-NNNN.json`: my review, one file per batch. Only lines that need a fix are listed, with the corrected English (and Spanish, where the Spanish itself was wrong). Each batch file records the range it covered, so a missing range = not yet reviewed.

Rules applied (agreed after research, Dec 2026):
1. If the sentence names who/what le refers to (a + noun, or the topic is explicit), the English names that.
2. Service lines where staff talk to a customer about the customer's item and nothing is named: Spanish leaves le open (you, or the item). The literal English shows both, e.g. "to you/them (the shoes)".
3. Otherwise: body part -> its owner; gustar/doler/olvidar-type -> the person who feels it; an object being affected -> that object; a person receiving/being told -> that person (usted = you).
4. Spanish kept as natives say it: singular le with a plural noun after the verb is fine; les when referring back to plural things already mentioned.
