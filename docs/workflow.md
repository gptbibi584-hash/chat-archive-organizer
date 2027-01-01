# Annotation contract

Input files are explicit JSON arrays. Example for normalized input:

```json
[{"provider":"manual","id":"c1","title":"Toy question","messages":[{"id":"m1","role":"user","text":"Choose A.","attachments":[{"name":"toy.pdf"}]}]}]
```

Run inspect and use the exact SHA in the returned message. The following is illustrative; replace the placeholder hash with the real inventory value. Offsets are **zero-based Unicode code point** offsets, end exclusive, not UTF-16 offsets or bytes. Long quotes are bounded to 4096 characters.

```json
{
  "registry":{"old-study":"#1"},
  "projects":[{
    "key":"study-a",
    "kind":"research",
    "title":"Study A",
    "members":[{"provider":"manual","conversation_id":"c1","message_id":"m1"}],
    "notes":[{
      "kind":"decision",
      "text":"Choose A.",
      "refs":[{"provider":"manual","conversation_id":"c1","message_id":"m1","sha256":"REPLACE_FROM_INSPECT","start":0,"end":9,"quote":"Choose A."}]
    }]
  }],
  "reviews":{}
}
```

Notes: decision, conclusion, argument, fact, task. `fact` denotes a claim recorded in the conversation, not externally established truth. Note text is an annotation, not automatically certified by its exact quote. A user source is necessary for a decision but not sufficient to prove agreement; the human checks meaning. Distinct notes are retained, including contradictory notes. Only identical annotation+source records are deduplicated. Sort order is deterministic, not a chronology or precedence ranking.

Review: after a first `plan`, supply under `reviews["study-a"]` an integer score (0–100), `reviewer` identifier, `project_sha256` copied from plan, booleans `empirical` and `files_sufficient`, `material_ids` (owner-declared short stable identifiers, never opened), and `evidence_refs` (exact anchored spans within that project's members). For a new research label the gate requires score >=80, both declarations true, one or more material identifiers and one or more valid evidence anchors. No claim of external evidence validation. Existing labels remain when review is stale; investigate rather than deleting them. Missing assessments, changed fingerprints, low scores and insufficient evidence remain distinct states.

Output layout:
- `#0/ledger.json`: full question index, source catalog, input receipts and unassigned message IDs.
- `#0/registry.json`: proposed stable labels (including retired/reserved numbers).
- `#N/`, `@N/` and `candidates/<hash>/`: concise plain-text digest, complete annotated project ledger.
- `archive/<hash>.json`: one normalized visible text record per conversation. No raw provider originals or attachment bytes copied.
- `manifest.json`: relative paths, byte sizes and SHA-256. Incomplete writes leave a marker when possible. Verification is not a signature or proof of authentic historical data.

Do not edit generated snapshots in place. Update annotations and produce a new snapshot. `diff OLD NEW --out NEW_DIFF.json` identifies revised/missing/added content and registry discrepancies. The archive is append-by-snapshot, not a multi-writer database. The generated digest is short text, not guaranteed to fit a printed page.
