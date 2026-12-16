![RelayCrew routes five unique findings to two specialist agents and a reviewer](overview.svg)

# RelayCrew

[![Tests](https://github.com/prottete/relaycrew/actions/workflows/test.yml/badge.svg)](https://github.com/prottete/relaycrew/actions/workflows/test.yml)  ·  **Python 3.12+**  ·  [Project collection](https://github.com/prottete)

Two systems report a problem at the same time. Should one agent summarize the whole batch, or should each specialist see only the evidence it needs? RelayCrew implements the second approach with a supervisor, two concurrent specialists and a review step.

## Run the demo

Python 3.12+, standard library only. The default run works offline without a model.

```sh
python relaycrew.py batch.json
python -m unittest -v
```

[Inspect the input](batch.json) · [Compare the complete output](review.json)

| Stage | Decision | Result for the demo |
| --- | --- | --- |
| Supervisor | Validate the schema, deduplicate by source and ID, sort by priority | 6 rows become 5 findings |
| Identity specialist | Review sign-in windows | 2 references |
| Capacity specialist | Review CPU and memory peaks | 3 references |
| Reviewer | Verify that every reference appears exactly once | 2 cards for a human |

## Try a local model

If a local [Ollama](https://docs.ollama.com/api/generate) server is running, substitute a model you have installed for `MODEL_NAME`.

```sh
python relaycrew.py batch.json --model MODEL_NAME
```

Each specialist sends only its own references and summaries to the loopback endpoint. The model proposes one question and cites its inputs. Missing, repeated or invented references invalidate the proposal. A specialist gets two attempts and then uses a fixed question. The output records the mode and attempt count for each card.

**Trust boundary.** The supervisor sets severity and routing in code. Model text remains untrusted. A valid reference list cannot establish that an explanation is correct. There is no command runner, external action or automatic remediation. Use a local-only model and synthetic inputs while experimenting. The tests use injected model responses.

## Connect the projects

From a parent directory holding all three repositories, run the following.

```sh
python relaycrew/relaycrew.py kernelscope/findings.json eventloom/findings.json
```

The files from [KernelScope](https://github.com/prottete/kernelscope) and [Eventloom](https://github.com/prottete/eventloom) use four string fields. The accepted sources are `kernelscope` and `eventloom`, and the accepted severities are `low`, `medium` and `high`. IDs must match `[a-zA-Z0-9._-]{1,96}`. Each summary is limited to 500 characters. One run accepts up to 100 rows before deduplication.

**Failure experiment.** Change only the summary of the duplicate at the end of a copy of the batch. Planning stops before either specialist runs. [Switchyard](https://github.com/prottete/switchyard-n8n) explores a different policy by isolating conflicts and continuing with the remaining input.

## Design reference

[LangGraph Supervisor](https://github.com/langchain-ai/langgraph-supervisor-py) inspired the delegation pattern. This implementation uses a small Python worker pool and an explicit evidence check.
