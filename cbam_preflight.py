import json
import sys
import os
from datetime import datetime, timezone

CHECKOUT_URL = "https://lemonsqueezy.com"
PARTNER_CONTACT = "arthurdubois.work@gmail.com"

CBAM_BENCHMARKS = {
    "7207": {"name": "Semi-finished Iron/Steel (Billets/Slabs)", "eu_default_tco2": 2.15, "markup_factor": 1.15},
    "7208": {"name": "Hot-Rolled Flat Steel Coils", "eu_default_tco2": 2.38, "markup_factor": 1.15},
    "7214": {"name": "Steel Bars & Rods (Rebar)", "eu_default_tco2": 1.98, "markup_factor": 1.15},
    "7601": {"name": "Unwrought Aluminum (Ingots/Billets)", "eu_default_tco2": 8.64, "markup_factor": 1.20},
    "7604": {"name": "Aluminum Bars, Rods & Profiles", "eu_default_tco2": 9.45, "markup_factor": 1.20},
    "2523": {"name": "Portland Cement / Clinker", "eu_default_tco2": 0.88, "markup_factor": 1.10}
}

REQUIRED_FIELDS = [
    "cn_code",
    "net_mass_tonnes",
    "direct_emissions_tco2_per_t",
    "indirect_emissions_tco2_per_t",
    "electricity_emission_factor_tco2_mwh",
    "installation_id",
    "verifier_accreditation_id"
]

def audit_cbam_payload(filepath, ets_price_eur=82.50):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    shipments = data.get("shipments", [data] if isinstance(data, dict) else data)
    blockers = []
    warnings = []
    total_actual_eur = 0.0
    total_default_penalty_eur = 0.0

    for idx, item in enumerate(shipments, 1):
        missing = [k for k in REQUIRED_FIELDS if item.get(k) in (None, "", 0) and k not in ("indirect_emissions_tco2_per_t",)]
        cn = str(item.get("cn_code", ""))[:4]
        tonnes = float(item.get("net_mass_tonnes", 0.0))

        if cn not in CBAM_BENCHMARKS:
            blockers.append(f"Shipment #{idx}: CN Code '{cn}' unrecognized or outside core Annex I Steel/Aluminum/Cement tables.")
            continue

        bench = CBAM_BENCHMARKS[cn]
        default_intensity = bench["eu_default_tco2"] * bench["markup_factor"]
        default_cost = tonnes * default_intensity * ets_price_eur
        total_default_penalty_eur += default_cost

        if not item.get("verifier_accreditation_id"):
            blockers.append(
                f"Shipment #{idx} ({bench['name']}): Missing EU-accredited verifier ID. "
                f"EU Customs/Registry forces punitive Default Markup ({bench['markup_factor']}x) -> EUR {default_cost:,.2f} CBAM certificate liability."
            )

        if item.get("electricity_emission_factor_tco2_mwh", 0) > 0.70 and not item.get("ppa_or_grid_proof"):
            warnings.append(
                f"Shipment #{idx}: High grid emission factor ({item.get('electricity_emission_factor_tco2_mwh')} tCO2/MWh). "
                f"Attach PPA / REC proof to prevent EU default indirect-emission fallback."
            )

        if missing:
            blockers.append(f"Shipment #{idx}: Missing mandatory EU CBAM Registry XML fields: {', '.join(missing)}")

        actual_intensity = float(item.get("direct_emissions_tco2_per_t", 0.0)) + float(item.get("indirect_emissions_tco2_per_t", 0.0))
        if actual_intensity > 0:
            actual_cost = tonnes * actual_intensity * ets_price_eur
            total_actual_eur += actual_cost
        else:
            total_actual_eur += default_cost

    overpayment = max(0.0, total_default_penalty_eur - total_actual_eur)

    print("=" * 72)
    print(f"EU CBAM 2026 DEFINITIVE REGIME PRE-AUDIT | {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"File: {os.path.basename(filepath)} | Shipments: {len(shipments)} | EU ETS Ref: EUR {ets_price_eur:.2f}/tCO2")
    print("=" * 72)

    for b in blockers:
        print(f"[BLOCKER] {b}")
    for w in warnings:
        print(f"[NOTICE]  {w}")

    print("-" * 72)
    print(f"Estimated Liability (Verified Actuals): EUR {total_actual_eur:,.2f}")
    print(f"Punitive Default-Markup Exposure:     EUR {total_default_penalty_eur:,.2f}")
    print(f"PREVENTABLE DEFAULT MARKUP BLEED:     EUR {overpayment:,.2f}")
    print("-" * 72)

    if blockers or overpayment > 0:
        print("AUTOMATED CBAM XML GENERATION & VERIFICATION-READY DOSSIER:")
        print(f"-> Convert plant energy logs into EU CBAM Registry XML + Mill Audit Pack:")
        print(f"   {CHECKOUT_URL}")
        print(f"-> Export Association / Customs Broker Batch API (>10 containers): {PARTNER_CONTACT}")
    print("=" * 72)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cbam_preflight.py <shipment_emissions.json> [eu_ets_price_eur]")
        sys.exit(1)
    ets = float(sys.argv[2]) if len(sys.argv) > 2 else 82.50
    audit_cbam_payload(sys.argv[1], ets)
