# Direct USDT / USDC settlement — future optional payment method

Status: planned, all markets/assets/networks disabled. No wallet generated, no keys collected, no live payment or gateway integration. NEXUS receives consideration for its own SaaS invoice only; not a crypto exchange, custodian, remittance service or customer balance/payout platform. Fiat-denominated price and statutory invoice remain authoritative. Stablecoin transfer is optional settlement, not an investment product or guaranteed USD equivalence.

## Asset and network candidates
USDT native issuer-supported tokens on TRON and Ethereum; USDC native issuer-supported tokens on Solana, Base and Ethereum. These are candidates, not approved rails. Confirm official issuer token identity and current chain support at admission; reject bridged, wrapped, lookalike and unsupported tokens. Circle's current native USDC list does not include TRON. Do not assume USDT and USDC use the same networks. Do not hard-code contract addresses or finality thresholds in planning. Verify fees, supported settlement wallet, finality, liquidity, screening and lawful off-ramp before enabling any combination.

## Future invoice lifecycle
1. Existing membership price/contract/invoice in approved fiat currency. Customer selects permitted asset and network; approved time-limited quote specifies token units, expected receipt, destination and network fee responsibility. No arbitrary model-controlled payment instructions.
2. Merchant-owned treasury-controlled receiving destination, uniquely attributable payment intent, read-only observation and verified chain receipt. Customer pays manually for each renewal; reminders and grace policy; no autonomous wallet pulls, allowance approvals or customer private keys. Annual billing optional.
3. Validate asset/network, amount, recipient, canonical transaction/log identity, success, finality and compliance approval before crediting invoice. Detect duplicate or conflicting claims; pending receipt is not paid. Separate late/short/excess/wrong-chain funds into controlled review, do not promise reversibility or recovery.
4. Record original fiat invoice, units/quote, transaction proof, finality, payer/organization evidence, fees, actual conversion/settlement and accounting differences in existing immutable ledger. No duplicate credit after retries, reorgs, restore or multi-observer deliveries. Keep sensitive financial data out of public metadata.
5. Activate or renew subscription once only after authorized settlement. Refunds or treasury transfers require separate human approval and independent verification; no automatic refund to arbitrary sender. Do not mix client custody and company treasury.

## Cost and risk
Direct receipt may remove payment-processor percentage, but not blockchain network fees, address/treasury operating costs, RPC, compliance screening, liquidity/FX spreads, conversion/off-ramp fees, accounting and risk of freeze, issuer failure or depeg. Customer can pay disclosed network fee in addition to invoiced token amount if permitted; merchant's cost recovery follows transparent P23 pricing policy. Compare all-in net collected fiat against card/bank rails; do not promise zero-fee settlement. Maintain approved exposure/concentration and settlement policies, segregated treasury, hardware/isolated signing, dual control, encrypted recoverable key management by authorized treasury staff, read-only application observers. No application/model access to mnemonic or signing key. Suspend new acceptance when price, finality, screening or issuer conditions are unreliable; comply with lawful freezes and investigation, never reroute to circumvent restrictions. No real funds in certification.

## Jurisdiction decision matrix
All entries are research/approval gates, not legal authorization.
- CO: candidate for merchant own-service settlement only after Colombian counsel/accountant confirms contract, invoice/valuation, taxes, exchange and AML/reporting scope. SFC says cryptoassets are not legal tender and acceptance is voluntary.
- MX, CL, PE: disabled until local legal opinion on merchant acceptance, tax/valuation, foreign exchange, AML obligations, banking/off-ramp and provider licensing. Do not infer merchant permission from a crypto exchange's registration.
- ES/EU: disabled until current MiCA issuer/token and relevant CASP/payment rules, taxation, sanctions and privacy are reviewed. USDC may be a candidate subject to actual current authorization; USDT not assumed eligible. ESMA restricts EU CASP services concerning non-compliant stablecoins; do not generalize that into a merchant-specific legal conclusion.
- US: disabled until entity/state/federal scope, stablecoin rules, sanctions and tax/valuation/accounting reviewed. OFAC sanctions apply to covered persons regardless of fiat or digital currency.
- AE: USD stablecoin acceptance for ordinary SaaS sales by a merchant in UAE is not a default option. CBUAE Payment Token Services Regulation restricts merchant acceptance of virtual assets, including foreign payment tokens. Keep USDT/USDC disabled unless qualified counsel establishes affirmative permitted structure and regulator requirements. Consider licensed dirham payment tokens only in a future separately approved study.

FATF risk-based guidance distinguishes accepting virtual assets for own goods/services from acting as a VASP; local definitions and obligations still govern. Require risk-based customer/beneficial-owner verification, source-of-funds and sanctions screening where appropriate, evidence retention, review escalation and reporting where required. No automated acceptance of unknown or prohibited counterparties. A wallet address alone does not establish lawful source.

## Research references reviewed 2026-12-02
- Tether official supported protocols: https://tether.to/es/supported-protocols/
- Circle official USDC native chains: https://www.circle.com/usdc
- Colombia SFC: https://www.superfinanciera.gov.co/publicaciones/10115324/que-son-los-activos-digitales-o-criptoactivos/
- FATF virtual asset guidance: https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Guidance-rba-virtual-assets-2021.html
- MiCA: https://eur-lex.europa.eu/eli/reg/2023/1114/oj/eng ; ESMA: https://www.esma.europa.eu/press-news/esma-news/esma-sets-out-supervisory-expectations-services-related-unauthorised
- OFAC: https://ofac.treasury.gov/faqs/560
- UAE central bank: https://rulebook.centralbank.ae/en/rulebook/payment-token-services-regulation

## Phase allocation
P23 STABLE-001: invoice, approved asset/network and settlement contract; P24 PAY-003: actual fee and treasury economics; P25 PAY-004: observation/recovery/reconciliation; P26 PAY-005: backup and recovery without replay; P27 STABLE-002: regulatory and treasury authority; P28 PAY-007: measured chain cost/throughput; P29 STABLE-003: fault and finality proofs; P30 STABLE-004: exact backend certification; P31 PAY-010: release and treasury/incident runbooks; P32 STABLE-005: separately authorized merchant/asset/network/market activation. Frontend later: verified payment instructions, total and network fee disclosure, quote expiry, confirmation state, invoice and support. No automatic wallet debits. All requirements are planning, not production readiness.
