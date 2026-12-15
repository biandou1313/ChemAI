# Tasks

## 1. Config + embedder

- [x] 1.1 Add Chroma path / embed model / test-mode settings and verify they load from env with documented defaults
- [x] 1.2 Implement DashScope embedder + MD5 pseudo-vector fallback and verify unit tests for both paths and dimension length

## 2. Index + sync

- [x] 2.1 Implement KP chunk id + embed-text builder and verify multi-KP id/`::kp-n` unit tests
- [x] 2.2 Implement upsert + smart rebuild (non-empty / dim / count guards) and verify rebuild-skip vs wipe tests on temp Chroma
- [x] 2.3 Expose incremental upsert hook for bank import and verify a fixture question appears after upsert

## 3. Two-layer retrieve + HTTP

- [x] 3.1 Implement keyword Top-20 + Chroma refine + id collapse + Chroma-error degrade and verify retrieve unit tests
- [x] 3.2 Add authenticated similar-question HTTP route (not whitelisted) and verify 401 / teacher 200 / student 403 tests

## 4. Integration smoke

- [x] 4.1 Pytest: upsert → search returns expected question; force Chroma failure path returns keyword results
- [x] 4.2 Run focused vector tests and verify all pass offline (MD5 mode)

## Workflow follow-up

- Archive `question-vector-retrieval` after apply + review; sync capability into `openspec/specs/`.
- Wire upsert into `exam-bank-lifecycle` import path when that change is applied.
- Later: generate RAG inject (≥3 hits), Agent search tools, Doc 40 GraphRAG.
