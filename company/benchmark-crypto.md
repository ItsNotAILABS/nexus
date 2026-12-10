# Sovereign Envelope — competitive engineering baseline
Observed source: https://github.com/ItsNotAILABS/CyberSecurity-AI/pull/8 head 30bf157f7809b6da1a40fe8c8b21f1c37e955dc8. Main at 524116120380bf5f2fbc32609ed18d26af727f13. Prior preview passed 301 tests before the latest head; do not attribute those results to the latest head.
## Baselines
HashiCorp Vault Transit / OpenBao Transit provide versioned named keys, data-key generation and rewrap. https://developer.hashicorp.com/vault/docs/secrets/transit ; https://openbao.org/docs/secrets/transit/
Google Tink Streaming AEAD supports authenticated segment encryption for files beyond available memory. https://developers.google.com/tink/streaming-aead
These are reference capabilities, not assertions that the products share identical threat models.
## Gaps and acceptance
1. Streaming: 1 GiB deterministic fixture, bounded peak memory, truncation/reordering/cross-file substitution rejection, independent library interoperability where specified.
2. Key lifecycle: managed key versioning, explicit authority, atomic policy checks, rotation and recovery with documented revocation boundary; no secret in logs.
3. Persistent storage: authenticated tenant identity, ciphertext-only object storage, durable metadata, isolation tests, backup restore and interruption tests.
4. Security: threat model, known-answer vectors, malicious input tests, independent reviewer and unresolved findings.
5. Operations: deployment commit identity, smoke checks, measured p50/p95/p99 with workload and machine, SLO target, restore drill and rollback.
6. Differentiation hypothesis: portable encrypted artifacts plus bounded agent capabilities and verifiable lineage. Demonstrate against a baseline, don't call conventional crypto novel.
7. Customer proof: a real application integration and repeatable onboarding, support and cost model.
Current v0.3 is an early local-first workspace, not a competitor-equivalent managed KMS. Do not publish a superiority claim without matched evidence.
