# ADR-012: Defects fixed inside this program
Status: proposed (G1 rev 3).
- In scope (they sit in the path we change): wallet audit false mismatches (reservations, Frozen wallets); broken Default Payable/Receivable party combinations; missing Polemarch KYC Approver role; medusa_customer_id conflict with medusync (the id moves to TradingParty, so polemarch stops re-adding it on Customer); raw Aadhaar in plain text; wrong 'Payable' comments; number cards that count Sales Invoices.
- Out of scope, proposed as a separate task: Investment-class purchase debited to the Trading account; Purchase cancel ignoring transfer disposals; COGS cost center; unscheduled auto-classify job; verify_engines step 19.
