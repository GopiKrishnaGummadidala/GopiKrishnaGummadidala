# AI issue-triage demo

A small, inspectable Python demo that turns an issue report into a structured triage
recommendation: priority, component, supporting evidence, follow-up questions, and
diagnostic next steps. React and Angular reports use identical triage criteria.

This is a new portfolio demonstration, **not the production agent mentioned in my
profile**. It does not substantiate the production project's reported ~50% reduction
in manual triage. No production code, customer data, or benchmark results are included.

## Try it without credentials

Requires Python 3.10+; no packages to install. From the repository root:

```powershell
python demos/issue-triage/triage.py
```

This replays a **hand-authored illustrative fixture**, clearly labeled
`offline-fixture-not-ai`. It makes no API calls and does not classify new inputs.
Inspect [the example issue and recommendation](sample.json) directly on GitHub.
The example follows a checkout failure across React and Angular clients into a
backend investigation, while explicitly leaving production impact unresolved.

## Run real AI inference

Set `OPENAI_API_KEY` in your local environment, then run:

```powershell
python demos/issue-triage/triage.py --live
# Or supply your own JSON file with nonempty title and body strings:
python demos/issue-triage/triage.py --live --issue issue.json
```

Live mode sends the supplied issue to OpenAI and incurs API usage charges. Use
synthetic or sanitized reports. Never commit API keys. `--model` or `OPENAI_MODEL`
overrides the default `gpt-4.1-mini`; your account must support the selected model
and structured output. API credentials are separate from a GitHub login.

## Design

```mermaid
flowchart LR
    A[Issue JSON] --> B[Input validation]
    B --> C[OpenAI structured output]
    C --> D[Local result validation]
    D --> E[Human review]
```

- Uses the [Responses API and JSON Schema structured output](https://developers.openai.com/api/reference/resources/responses/methods/create).
- Keeps issue text separate from instructions and treats it as untrusted input.
- Requests exact evidence excerpts and missing information, rather than a claimed fix.
- Rejects malformed, refused, or incomplete output; does not silently substitute a fixture.
- Sets `store: false`, bounds input size, and applies a network timeout.
- Produces recommendations only: no repository writes, command execution, or issue closure.

Schema validity does not establish factual accuracy. A human must verify quoted
evidence, priority, and component before acting. Prompt instructions reduce risk
but do not guarantee resistance to prompt injection.

## Verification and limits

```powershell
python -m unittest discover -s demos/issue-triage -v
```

Tests cover fixture evidence, schema validation, response parsing, incomplete or
refused responses, and missing credentials. They do not measure model quality.
Live inference requires separate verification with your own API credentials.

For a production extension, add a labeled evaluation set (including ambiguous and
adversarial reports), measure priority/component accuracy and abstention, and require
human approval before any GitHub integration writes labels or comments.
