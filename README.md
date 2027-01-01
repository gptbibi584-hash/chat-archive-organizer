# Chat Archive Organizer

**Research conversations → source-anchored knowledge projects.**  
研究對話 → 可追溯研究議題帳本｜v0.1.0-preview

Most export tools organize chats as files. This project organizes **research questions**, while keeping each imported conversation once. A single message may contribute to more than one project; cross-model notes are consolidated only after explicit topic assignment. The local registry keeps study numbers stable.

## Original workflow contribution

This implementation formalizes the project owner's research practice (TH / EHAI Lab): one digest per question, not per chat; five kinds of notes (decisions, conclusions, arguments/terminology, fact claims, tasks); unrelated chats archived without summaries; research branches proposed only after a version-specific owner-declared assessment reaches 80/100 and reports empirical material and sufficient files. The shared index is `#0`; research is `#N`; other tasks are `@N`.

The distinctive mechanism is **question-centric, version-bound provenance**:
1. A message is identified by provider, conversation and message, not by title or text similarity.
2. A human/agent annotation contains an exact source span and fingerprint. Multiple chats can feed one project; one message can feed multiple projects.
3. Assessment binds to the exact project membership, source record fingerprints and notes; revisions invalidate a previous score. Existing labels are not recycled. Newly proposed labels fill unused gaps.
4. A deterministic snapshot contains a one-page-style plain-text digest (up to three short entries per category), full ledger and original imported visible text once. Raw input byte hashes distinguish different exports.
5. Compare snapshots; verify hashes; re-create from the same inputs to detect changed contents even if an altered manifest is self-consistent.

This is an original implementation of that workflow, not a claim that no earlier provenance or archive system exists. The score and evidence declarations are supplied by the reviewer; the software does **not** establish originality, empirical validity, file presence or factual truth.

## Try the synthetic demo

Python 3.10+; standard library only. No accounts, API keys, network, downloads, deletion or third-party dependency. Run from the checked-out folder. The example output paths must not exist.

```sh
python organizer.py inspect --input chatgpt examples/chatgpt.json --input claude examples/claude.json --out demo-inspect.json
python organizer.py plan --input chatgpt examples/chatgpt.json --input claude examples/claude.json --annotations examples/annotations.json --out demo-plan.json
python organizer.py build --input chatgpt examples/chatgpt.json --input claude examples/claude.json --annotations examples/annotations.json --out demo-output
python organizer.py verify demo-output
python organizer.py verify demo-output --input chatgpt examples/chatgpt.json --input claude examples/claude.json --annotations examples/annotations.json
python organizer.py diff demo-plan.json demo-output/#0/ledger.json --out demo-delta.json
python -m unittest discover -s tests -v
```

On shells that treat `#` specially, quote the path `"demo-output/#0/ledger.json"`. Windows PowerShell and macOS/Linux can use the same commands with an available Python interpreter.

Expected result: 3 conversations, 5 visible messages, 4 assigned, 1 archive-only conversation, 2 multi-project messages. Fictional map study gets `#2`, a tentative study stays in `candidates/`, and a task gets `@1`. Existing `#1` and `#3` remain reserved. No actual historical claim is presented by examples.

## Import your own data privately

Only use locally supplied, authorized JSON files, not ZIPs, browser tokens, HTML, remote URLs or unknown executables. Three input formats:
- `chatgpt`: array of conversation objects with `id`, `mapping`, `current_node`. Imports visible active branch only; other branches remain in the unmodified original export.
- `claude`: array with `uuid`, `name`, `chat_messages`; visible text only.
- `normalized`: array of `provider`, `id`, `title`, `messages`; use for other assistants after explicitly checking their export schema.

Supported schema subsets are demonstrated by synthetic fixtures; **real provider export versions and Claude/Gemini/Codex CLI installation have not been verified**. Unsupported/non-text content is counted where recognized; attachments are descriptive names only, never opened, downloaded or moved. Preserve source exports outside this tool.

Use `inspect` to produce a private text inventory; an owner or locally authorized AI creates annotations. Use `plan` first with no reviews to obtain each `project_sha256`, assess the evidence separately, then provide a reviewer declaration and rerun. Review `#0/registry.json` before reusing it on later snapshots. Keep old versions, including unused assignments, to avoid accidental reuse. Do not upload generated private outputs.

Tutorial and annotation contract: [workflow](docs/workflow.md). [Security](SECURITY.md) · [Prior art and boundaries](docs/prior-art.md) · [Validation](docs/validation.md) · [Agent Skill](SKILL.md).

## 中文說明

這不是自動摘要器，也不是把每段聊天直接變成論文。真正的用途是將跨平台研究對話依議題分流，保留精華與原始文字的對應關係，避免將 AI 提案誤認成人類決定。研究潛力、資料與檔案充分性須由研究者確認；工具僅檢查已宣告的門檻及版本一致性。不同研究可引用同一對話，不重複搬運原文；日常無關內容只歸檔。此預覽版不修改原始對話、帳號、雲端、桌面或既有研究文件。

MIT license for the newly authored source and docs. No private conversations or third-party code included.
