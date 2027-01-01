# Validation record

2027-01-01, isolated Linux Python 3.12.16. Synthetic inputs only.

| Iteration | What was actually exercised |
|---|---|
| 1 | strict JSON, duplicate keys, stable input identity, 8 tests |
| 2 | active branch, stale/cyclic pointers, hidden and unsupported content, 14 cumulative |
| 3 | Claude visible messages, attachment descriptors, duplicate provider identity, 20 |
| 4 | Unicode quote spans, source fingerprint, missing and stale records, 26 |
| 5 | many-to-many assignments, typed notes, no assistant-only decisions, 34 |
| 6 | review gate 79/80, stale fingerprints, stable IDs and registry gaps, 43 |
| 7 | coverage, digest, single-copy archive and deterministic output, 51 |
| 8 | new output, file hash manifest, tampering and traversal rejection, 58 |
| 9 | CLI inspect/plan/build/verify and no raw content stdout, 63 |
| 10 | hidden tool recipient, assessment provenance, attachment changes and POSIX file mode, 68 |
| 11 | 120 structural field mutations and attachment path not read, 71 |
| 12 | snapshot differences, added/missing questions and registry discrepancy, 75 |
| 13 | exact input receipts and recomputation against tampered manifest, 78 |
| 14 | multi-provider ID collisions and deterministic receipts, 81 |
| 15 | control character escaping, original note retained, bounded digest, 84 |
| 16 | assessment-only and source-only changes, retained retired labels, 87 |
| 17 | Unicode paths, platform-unsafe titles, malicious manifest, extra dirs, incomplete marker, 91 |
| 18 | synthetic 500 conversations / 5,000 messages / 504 generated files, 92 |
| 19 | cross-provider demo, 80-point gate, existing-number gap, archive-only item and replay/diff, 93 |
| 20 | package inventory, clean extracted test and demo verification (recorded in delivery) |

Rounds 1–10 were implemented with observed failing tests followed by green results. Rounds 11–19 include new failure-driven fixes and distinct passing pressure/integration checks; they are not all red-green rewrites. The mutation run covers 120 structured changes across two tests; it is not exhaustive fuzzing. No third-party dependency is installed. The test suite uses no real conversations. The scale test is not a production benchmark or evidence of academic novelty.

GitHub Actions matrix is configured for Linux, Windows and macOS; only actual observed job conclusions can establish hosted test results. This does not establish physical device, real provider format, or Claude/Gemini/Codex agent integration. No autonomous LLM compliance test was performed. The preview is a local validator and knowledge organization protocol, not a full-service account archive tool.
