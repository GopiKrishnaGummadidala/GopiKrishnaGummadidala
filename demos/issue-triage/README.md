# AI Bug Tracker — workflow and triage demo

A small, inspectable Python demo that turns an issue report into a structured triage
recommendation: priority, component, supporting evidence, follow-up questions, and
diagnostic next steps. React and Angular reports use identical triage criteria.

This is a new portfolio demonstration, **not the production agent mentioned in my
profile**. It does not substantiate the production project's reported ~50% reduction
in manual triage. No production code, customer data, or benchmark results are included.

## Production workflow

The following describes my production AI Bug Tracker implementation. It is an
architecture overview based on my engineering experience, not a feature list for
the public Python demo below.

- **Inputs:** production bug documents from a configured folder, or Jira tickets
  labeled `AIBUGTracker`.
- **Orchestration:** LangGraph coordinates processing and logging around OpenAI
  API requests and responses.
- **Data protection:** masking and guardrails handle sensitive client data before
  an API request. If the checks still detect sensitive data, the workflow pauses
  for explicit developer confirmation before contacting OpenAI.
- **Traceability:** each processing step is documented and logged for human
  developer review, including the request/response stages.
- **Developer interaction:** the agent analyzes reports and answers follow-up
  questions within the same session, with human review throughout the workflow.

```mermaid
flowchart TD
    F[Configured folder: bug documents] --> I[Ingest report]
    J[Jira label: AIBUGTracker] --> I
    I --> L[LangGraph workflow]
    L --> M[Masking and data guardrails]
    M --> S{Sensitive data still detected?}
    S -->|Yes| H[Pause for developer review and confirmation]
    H -->|Revise input| M
    H -->|Explicitly approve request| Q[Log pre-request stage]
    S -->|No| Q
    Q --> O[OpenAI analysis]
    O --> R[Log response stage]
    R --> D[Human developer review]
    D -->|Follow-up question| L
```

The diagram summarizes the processing path; documentation and logging accompany
each step. It does not imply that raw sensitive data belongs in logs or that human
confirmation automatically makes a payload safe to disclose.

### Public demo scope

The runnable demo implements JSON input, a structured OpenAI response, local
output validation, and recommendations for human review. It **does not implement**
folder monitoring, Jira ingestion, LangGraph orchestration, automated masking,
sensitive-data guardrails, approval checkpoints, persistent conversation sessions,
or a production audit log. Use only synthetic or manually sanitized data with
`--live`. Those production features are described above rather than simulated as
working integrations.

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
