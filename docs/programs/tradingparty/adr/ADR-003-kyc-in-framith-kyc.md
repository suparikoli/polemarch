# ADR-003: KYC moves into framith_kyc; raw Aadhaar is purged
Status: proposed (G1 rev 3). Owner chose the vault on 2026-12-12.
- Decision: install framith_kyc on e16 (vault only, providers off, key outside the bench). Vault per TradingParty, external id field medusa_customer_id on TradingParty. Move DOB, PAN, demat, CMR, bank and DP details into vault items. Raw Aadhaar (custom_aadhaar_full) is sealed into the vault and then purged from Customer, not copied anywhere in plain text. Create the missing 'Polemarch KYC Approver' role.
- Consequences: PII is encrypted with logged reveal. The Sale Transfer Order print reads masked values or asks for a logged reveal.
