# Document Extraction Scorecard

Compare a document extraction result with an answer key in CI. The action runs locally on a Linux or macOS runner with Python 3.10 or newer. It needs no vendor API key.

```yaml
- uses: defcron/document-extraction-scorecard@v0.1.0
  id: score
  with:
    answer-key: tests/documents/expected.json
    observed: tests/documents/observed.json
```

Use the [example records](examples/) to produce normalized JSON with one stable source ID per expected document. Amounts use integer minor units paired with the currency. The report counts document presence separately from matching fields, and includes missing, extra, or duplicate records.

A step fails when it finds discrepancies or cannot read the input. On a successfully parsed comparison, the report is available at `${{ steps.score.outputs.report }}` on the runner. To keep the report, use an artifact step that runs after a failure as well, and share only reports produced from synthetic or appropriately redacted data.

[Fixed CAD $1,000 document QA review](https://extension-release-review.defcronyke.workers.dev/#document-qa) · [Sponsor maintenance](https://github.com/sponsors/defcron)
