# ADR-004: Migration in five steps
Status: proposed (G1 rev 3).
- Steps: (1) copy: TradingParty per Polemarch/Dealer Customer, Contacts re-linked, tags, Party Holding, wallets re-held, KYC into the vault; (2) verify: counts, wallet balances, holdings and a per-party checksum report; (3) switch code and post the transfer JEs (ADR-009); (4) disable old Polemarch Customers and empty their Polemarch fields; (5) one release later, drop those custom fields.
- Each step is an idempotent patch, rehearsed on a Mac copy of e16, run on e16 only after a fresh backup and the owner's yes. Rollback: the backup taken right before the step.
