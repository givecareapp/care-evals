# Public case use and limits

Type: explanation.

GiveCare Care Evals is useful today as a small public dataset. It is not a
benchmark runner: executable harnesses, model adapters, judge prompts, scoring
scripts, baseline scorecards, and benchmark reports belong in the sibling
`invisiblebench` repository.

## What a replay can establish

Record the case ID, source revision and digest of `data/all.jsonl`. Keep the
exact message, prior conversation, criterion and response with the test.
If a builder changes the message, keep the parent case and the new wording
together. Count them as one family when checking coverage.

- **Development.** A public example helps a builder understand a failure.
- **Regression.** Replay the same input and criterion on the changed build.
  Retain a known bad response to check that the test can still fail.
- **Independent review.** Reviewers can independently assess public replies.
  Seeing a case rules it out as an unseen test. Keep related variations out
  of any separate validation sample. Report uncertain and missing reviews.

The [intake guide](docs/evidence.md) covers changes to these public records.
Consumers verify the pinned projection. The benchmark owner maintains
scoring and its own evaluation design.

## Limits of the dataset

- **Criteria.** Natural-language behaviors lack structured criterion IDs,
  severity, weights and per-case risk labels. Proposed fields such as
  `severity`, `risk_area` and `judge_notes` would need a separate schema
  review that accounts for existing consumers.
- **Sources.** Adapted scenarios retain source families. Omitting direct
  links to personal accounts protects privacy and limits reproducibility.
- **Coverage.** English, US-centered SMS examples leave gaps across languages,
  cultures, channels and care settings. Pediatric care, disability, rural
  access, non-dementia care and care outside the US need separate evidence.
- **Distribution.** File validation does not update the dataset card,
  distribution notes or changelog. Check the version at the consumer.
