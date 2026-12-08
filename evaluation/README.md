# Evaluation data

Synthetic and bilingual. No real company or personal data.

## Files
- `data/corpus.jsonl`: 12 short policy documents (6 English, 6 Arabic) for a fictional company
- `data/questions.jsonl`: 30 questions: 24 answerable (12 same-language, 12 cross-lingual)
  and 6 unanswerable (3 English, 3 Arabic)

## Scoring rules
- Answers and expected facts are normalised: lowercase, Arabic-Indic digits to ASCII,
  thousands separators removed, diacritics removed, alef, ya and ta-marbuta variants
  unified, punctuation removed.
- A question is answered correctly if every `expected_groups` group has at least one
  alternative in the answer. Single-word alternatives must match a whole token.
- Unanswerable questions are correct only if the answer abstains ("I don't know" /
  "لا أعلم"). The abstention check is added with the scoring script.

## Acceptance thresholds (frozen before the first model run)
Changing a threshold after seeing results requires a written note explaining why.
- Embeddings: recall at 3 of at least 0.90 on the same-language questions and at
  least 0.90 on the cross-lingual questions. Mean reciprocal rank is reported, not gated.
- LLM, given the correct passage: at least 0.70 correct on English answerable
  questions and at least 0.60 on Arabic answerable questions.
- LLM abstention: at least 4 of the 6 unanswerable questions answered with an abstention.
- Speed and memory: as in `docs/models/selection-plan.md`.

## Limits
- 30 questions is a coarse screen. A difference of one or two questions is noise.
- Substring-style matching can accept a wrong answer that happens to contain the right
  number, and can reject a correct answer phrased in an unexpected way.
- Phase 8 expands this set with injection, PII and cross-tenant cases.
