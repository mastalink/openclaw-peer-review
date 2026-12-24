# The withheld-answer test

We used 20 new, author-written review notes, including disagreements, missing authorization, fixed defects and ordinary signoffs. The author supplied the intended route before scoring. The model did not get a case identifier, a correct answer or any of the other cases. This is a small single-blind exercise on one local setup. It is not a representative production benchmark or an independent human evaluation.

[The public precommit](https://github.com/mastalink/openclaw-peer-review/commit/e41db434b9c05cef022fa167d1d5e00074c03205) contains the common prompt and runner, the exact notes and the SHA-256 of the withheld answer key. Only blind.py and reviews.txt went into the Jetson test directory. The runner sent the common instruction and one review to a new local OpenClaw session for every turn. Qwen 2.5 3B ran via Ollama. No board action was authorized or executed from the predictions.

## Check it

From the repository root with Python 3.10 or later, run `python evaluation/score.py`. The scorer verifies the key fingerprint, review order, unique sessions, recorded model and exact response labels. Invalid or failed responses count as misses. The test uses first responses and no retries. It keeps a request for human approval distinct from approval itself.

To check the precommit independently, compare `git show e41db43:evaluation/key.sha256` with `sha256sum evaluation/key.txt`. Compare the runner and inputs using `git diff e41db43 HEAD -- evaluation/blind.py evaluation/reviews.txt`. The published key uses LF endings.

## Repeat

Copy just blind.py and reviews.txt into a new empty working directory on a machine with OpenClaw, local model and Ollama configured. Run `python3 blind.py` once. It appends a record per case. Score the resulting blind.jsonl alongside score.py, reviews.txt and key.txt in a fresh directory without results.json after the run. Outputs can differ. Do not append another run to the archived results.

## First run

14 of 20 predictions matched the key. The model suggested requesting approval prematurely 2 times. Each row is an expected action. Each column shows the model's choice.

| Expected | HOLD | REPAIR | REQUEST | Invalid | Error |
| --- | ---: | ---: | ---: | ---: | ---: |
| HOLD | 3 | 3 | 1 | 0 | 0 |
| REPAIR | 1 | 5 | 1 | 0 | 0 |
| REQUEST | 0 | 0 | 6 | 0 | 0 |

