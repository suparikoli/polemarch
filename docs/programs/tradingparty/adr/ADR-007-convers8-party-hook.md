# ADR-007: Convers8 learns party DocTypes through a hook
Status: accepted by the framith-unify master 2026-12-12 (plan v6 change note 3, framith_bridge 592b39a); unit cr8-party-hook, wave 1; waits for the owner's approval of plan v6. Shape: a plain list of DocType names, no fields or resolver; read permission on the DocType applies.
- Context: Convers8 Contact resolves parties for Lead and Customer only (inbox/api.py, record/lead.py).
- Decision: add a generic hook convers8_party_doctypes (a list of DocType names; parties resolve through native Contact Dynamic Links); polemarch registers TradingParty. Convers8 never names TradingParty. The Convers8 unit sorts which hard-coded lists are party lists and which are Customer-only on purpose (orders, addresses).
- Related: CR-2, a reply or tap event that Flow Engine can wait on (new in framith_cr8 and framith_flowengine).
- Consequences: change request to the framith-unify master session before wave 3.
