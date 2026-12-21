# cbam-2026-preflight

Zero-dependency Python CLI to pre-audit EU CBAM 2026 Definitive Regime shipment payloads (Steel CN 72xx, Aluminum CN 76xx, Cement CN 2523) and calculate preventable Default-Value Markup exposure before EU Customs / CBAM Registry submission.

## What It Catches Locally
- Missing EU-accredited verifier IDs triggering punitive 10%-30% default intensity markups
- Missing mandatory EU CBAM Registry XML installation and emission fields
- High grid emission factors (>0.70 tCO2/MWh) lacking PPA/REC documentation

## Quick Start
Run in terminal: python cbam_preflight.py samples/indo_steel_alu_shipment.json 82.50

## Automated CBAM Registry XML & Mill Verification Dossier
Convert raw mill electricity/fuel logs into compliant EU CBAM Registry XML + audit-ready PDF bundles (-) or contact arthurdubois.work@gmail.com for association/broker batch API access.
