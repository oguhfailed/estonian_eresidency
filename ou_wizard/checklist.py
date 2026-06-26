"""Final OÜ formation checklist and report generator."""
from dataclasses import dataclass, field
from datetime import date

from .name_check import NameCheckResult
from .share_capital import ShareCapitalPlan
from .virtual_office import VirtualOfficeProvider
from .payment_setup import PaymentProvider


@dataclass
class WizardState:
    founder_name: str = ""
    has_eresidency: bool = False
    company_name_result: NameCheckResult | None = None
    capital_plan: ShareCapitalPlan | None = None
    virtual_office: VirtualOfficeProvider | None = None
    payment_provider: PaymentProvider | None = None
    extra_founders: list[str] = field(default_factory=list)


def generate_report(state: WizardState) -> str:
    today = date.today().strftime("%d %B %Y")
    lines = [
        "=" * 65,
        "  ESTONIAN OÜ FORMATION REPORT",
        f"  Generated: {today}",
        "=" * 65,
        "",
        "STEP 1 — E-RESIDENCY",
        "-" * 40,
    ]

    if state.has_eresidency:
        lines.append("  [✓] e-Residency digital ID confirmed.")
    else:
        lines += [
            "  [!] You do not yet have e-Residency.",
            "      Apply at: apply.gov.ee  (€100-120 state fee, ~30 days processing)",
            "      You CANNOT register a company without a valid digital ID card.",
        ]

    lines += ["", "STEP 2 — COMPANY NAME", "-" * 40]
    if state.company_name_result:
        lines.append(state.company_name_result.report())
    else:
        lines.append("  [~] No name checked yet.")

    lines += ["", "STEP 3 — SHARE CAPITAL", "-" * 40]
    if state.capital_plan:
        lines.append(state.capital_plan.report())
    else:
        lines.append("  [~] Not configured.")

    lines += ["", "STEP 4 — VIRTUAL OFFICE / REGISTERED ADDRESS", "-" * 40]
    if state.virtual_office:
        lines += [
            f"  Selected: {state.virtual_office.name}  ({state.virtual_office.url})",
            f"  Cost    : €{state.virtual_office.monthly_eur:.0f}/mo",
            f"  Notes   : {state.virtual_office.notes}",
        ]
    else:
        lines.append("  [~] Not selected.")

    lines += ["", "STEP 5 — BANKING & PAYMENTS", "-" * 40]
    if state.payment_provider:
        lines += [
            f"  Selected: {state.payment_provider.name}  ({state.payment_provider.url})",
            f"  Cost    : €{state.payment_provider.monthly_eur:.0f}/mo",
            f"  Best for: {state.payment_provider.best_for}",
            f"  Notes   : {state.payment_provider.notes}",
        ]
    else:
        lines.append("  [~] Not selected.")

    lines += [
        "",
        "NEXT STEPS — REGISTRATION",
        "-" * 40,
        "  1. Log in to ettevotjaportaal.rik.ee with your e-Residency card",
        "  2. Start a new OÜ application (takes ~15 min online)",
        "  3. Pay state fee: €190 (standard) or €265 (same-day)",
        "  4. Company is registered within 1-3 business days",
        "  5. Get your registry code and open your bank account",
        "  6. Register for VAT if expected turnover > €40,000/yr",
        "",
        "USEFUL LINKS",
        "-" * 40,
        "  Business Register portal : ettevotjaportaal.rik.ee",
        "  Name availability check  : ariregister.rik.ee",
        "  e-Residency application  : apply.gov.ee",
        "  Tax & Customs Board      : emta.ee",
        "  e-Residency community    : community.e-resident.gov.ee",
        "",
        "=" * 65,
        "  Disclaimer: This tool provides guidance only. Verify all",
        "  requirements at official Estonian government portals.",
        "=" * 65,
    ]

    return "\n".join(lines)
