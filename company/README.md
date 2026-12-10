# Medina software-native company — operating kernel
NEXUS remains the federation authority. This module is a local durable company operations ledger, not a hosted service, autonomous workforce or company formation. Owner roles below are proposed functional responsibilities, not claims that employees or agents exist. No external execution or spending occurs.

## Business units
- Product & customer success: customer problem, onboarding, support, adoption, retention.
- Engineering: repository ownership, compatibility, code review, tested deployment.
- Security & reliability: threat models, independent review, incident response, recovery exercises.
- Research: hypotheses, reproducible datasets, independent baselines, limitations, publications.
- Operations & finance: accountable budgets, cost, vendor and legal review. No financial execution.
NEXUS coordinates; POCKET is policy/host boundary; CAPSULA isolates execution; MedinaMemorySystems preserves authorized knowledge. Each is a separate authority. Do not equate a logical namespace with tenant isolation.

## Persistent operating loop
Create a mission with product, accountable owner and measurable acceptance condition. Record evidence tied to exact source commit. Close only through an explicit review transition; production claims require independent review, test, deployment, recovery and security evidence. SQLite WAL preserves local state across processes, with atomic transitions. Back up the database and protect filesystem access. This is single-operator local persistence; no multi-tenant auth, cryptographic evidence authenticity, replicated DB, worker scheduler or automatic agent execution. Evidence records are references and attestations, not independently fetched proof.

## Use
python company/ops.py --db company.db init
python company/ops.py --db company.db create envelope-v03 crypto alfredo "Validate browser storage and release exact revision"
python company/ops.py --db company.db list
python -m unittest discover -s company -p 'test_*.py' -v

See `benchmark-crypto.md` for the first product's external comparison. A release claim is not a leaderboard score. Market readiness also requires customer discovery, economic viability and support.
