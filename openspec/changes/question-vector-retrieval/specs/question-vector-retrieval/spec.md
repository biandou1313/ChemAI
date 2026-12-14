# Spec Delta

## Purpose

Defines ChemAI question vector indexing and two-layer similar-question retrieval over ChromaDB with keyword fallback, embedding fallback for tests, and sync/rebuild rules for the `exam_questions` collection.

## ADDED Requirements

### Requirement: Per-knowledge-point vector chunks
The system MUST index questions into a persistent Chroma collection named `exam_questions` using one vector per knowledge-point association. Chunk ids MUST follow `{question_id}::kp-n`. Embedding input text MUST include knowledge point, question type, difficulty, source, stem excerpt, and answer when available.

#### Scenario: Multi-KP question yields multiple chunks
- **WHEN** a Question with N knowledge-point tags is upserted into the index
- **THEN** N vectors are stored with ids `{question_id}::kp-0` … `{question_id}::kp-(N-1)`

### Requirement: Embedding with offline fallback
Production embedding MUST use the configured DashScope text-embedding model (1024-d). When the embedding provider is unavailable or test mode is enabled, the system MUST use a deterministic MD5-based pseudo-vector so retrieval tests can run offline. If stored vector dimensionality mismatches the current embedder, the system MUST clear and rebuild the collection.

#### Scenario: Dimension mismatch triggers rebuild
- **WHEN** index build detects existing vectors with a different embedding dimension
- **THEN** the collection is cleared and rebuilt with the current embedder

### Requirement: Two-layer similar-question retrieval
Similar-question retrieval MUST first rank candidates by knowledge-point/keyword overlap (Top-20), then refine with Chroma cosine search (candidate-filtered when candidates exist, else full collection), returning Top-K ordered by similarity `1 - distance`. If Chroma fails, retrieval MUST degrade to keyword-only results without failing the whole request.

#### Scenario: Chroma failure degrades gracefully
- **WHEN** a similar-question search is requested and Chroma raises an error
- **THEN** the caller still receives keyword-ranked results and the request does not hard-fail solely due to Chroma

#### Scenario: Candidate-scoped vector refine
- **WHEN** keyword layer yields candidates
- **THEN** vector search is constrained to those candidate question ids before returning Top-K

### Requirement: Smart rebuild and incremental upsert
The system MUST provide a build-from-bank operation that skips rebuild when the collection is non-empty, dimensions match, and vector count meets the expected threshold; otherwise it rebuilds. The system MUST provide incremental upsert for newly saved/imported questions so bank write paths can append without full rebuild.

#### Scenario: Healthy index skips rebuild
- **WHEN** build-from-bank runs against a collection that already satisfies non-empty, dimension, and count checks
- **THEN** the existing index is retained without a full wipe

#### Scenario: Import triggers incremental upsert
- **WHEN** questions are imported into the exam bank and the vector service upsert hook is invoked
- **THEN** new KP chunks for those questions appear in `exam_questions` without requiring a manual full rebuild

### Requirement: Teacher-authenticated retrieval access
Retrieval HTTP (if exposed) and service entry points used by teaching APIs MUST require authentication and MUST NOT be on the public auth whitelist. Students and parents MUST NOT receive teacher bank vector search privileges via this capability.

#### Scenario: Unauthenticated search rejected
- **WHEN** a client calls the similar-question search endpoint without a Bearer token
- **THEN** the system responds 401
