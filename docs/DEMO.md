# Local demonstration

This demonstration uses the repository's non-sensitive
[`operations.md`](../examples/sample_documents/operations.md). It starts the
local API, ingests that text file, asks an answerable question, inspects its
citations and graph, asks a question with no matching corpus terms, then
deletes the document.

Install the package first with `python -m pip install -e ".[dev]"`. In one
PowerShell window:

```powershell
$env:EVIDENCEGRAPH_DATA_DIR = "data\demo"
evidencegraph --host 127.0.0.1 --port 8000
```

In another PowerShell window:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/health

$document = curl.exe -sS -F "file=@examples\sample_documents\operations.md" `
  http://127.0.0.1:8000/documents | ConvertFrom-Json

$answer = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -ContentType "application/json" `
  -Body (@{ question = "What is the default chunk size and overlap?" } |
    ConvertTo-Json -Compress)
$answer | Select-Object state, question_id, citations

$graph = Invoke-RestMethod -Uri "http://127.0.0.1:8000/graphs/$($answer.question_id)"
$graph | ConvertTo-Json -Depth 6

$unsupported = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask `
  -ContentType "application/json" `
  -Body (@{ question = "Quasars xenon nebulae?" } | ConvertTo-Json -Compress)
$unsupported | Select-Object state, citations

Invoke-RestMethod -Method Delete `
  -Uri "http://127.0.0.1:8000/documents/$($document.id)"
Invoke-RestMethod -Uri http://127.0.0.1:8000/documents
```

## Observed output

The final installed-wheel smoke run used the same sample and request sequence:

- `/health`: HTTP 200, `status=ok`.
- Document ingestion: HTTP 200.
- Answerable question: HTTP 200, state `unassessed`, one citation; graph
  inspection returned three nodes. `unassessed` is not verified correctness.
- No-overlap question: HTTP 200, state `unavailable` (the application's
  abstaining state).
- Deletion: `deleted=true`; the document list became empty and the earlier
  graph lookup returned HTTP 404 after cleanup.

This is a local HTTP smoke test against the installed wheel, not a browser
test or a claim that lexical matching reliably identifies unanswerable
questions. Common-word overlap can still produce non-abstaining `unassessed`
responses.
