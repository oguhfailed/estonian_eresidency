"""Interactive CLI wizard for Estonian OÜ formation."""
import sys

from .name_check import NameCheckResult
from .share_capital import advise_capital, MINIMUM_CAPITAL
from .virtual_office import compare_providers as compare_offices, PROVIDERS as OFFICE_PROVIDERS, get_provider
from .payment_setup import compare_providers as compare_payments, PROVIDERS as PAYMENT_PROVIDERS
from .checklist import WizardState, generate_report


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        val = input(f"{prompt}{suffix}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nWizard cancelled.")
        sys.exit(0)
    return val if val else default


def ask_yes_no(prompt: str, default: bool = True) -> bool:
    hint = "Y/n" if default else "y/N"
    raw = ask(f"{prompt} ({hint})", "")
    if not raw:
        return default
    return raw.lower().startswith("y")


def divider(title: str = ""):
    width = 65
    if title:
        pad = (width - len(title) - 2) // 2
        print(f"\n{'─' * pad} {title} {'─' * (width - pad - len(title) - 2)}")
    else:
        print("\n" + "─" * width)


def run_wizard():
    state = WizardState()

    print("=" * 65)
    print("  ESTONIAN OÜ FORMATION WIZARD")
    print("  Guided setup for e-residents forming a private limited company")
    print("=" * 65)

    # ── Step 0: founder identity ────────────────────────────────────────
    divider("STEP 1 · E-RESIDENCY CHECK")
    state.founder_name = ask("Your full name")
    state.has_eresidency = ask_yes_no("Do you already have Estonian e-Residency?")

    if not state.has_eresidency:
        print()
        print("  You'll need e-Residency before you can register a company.")
        print("  Apply at: apply.gov.ee")
        print("  State fee: €100–120  |  Processing time: ~30 days")
        print("  The wizard will continue so you can plan ahead.")
    else:
        print("  ✓ Great — you're ready to proceed.")

    # ── Step 1: company name ─────────────────────────────────────────────
    divider("STEP 2 · COMPANY NAME")
    print("  Rules: must end with 'OÜ', 3–200 chars, no restricted words.")
    print()
    while True:
        name = ask("  Desired company name (include OÜ)", f"{state.founder_name.split()[0]} Consulting OÜ")
        result = NameCheckResult(name)
        print()
        print(result.report())
        print()
        if result.available:
            state.company_name_result = result
            break
        retry = ask_yes_no("  Try a different name?", default=True)
        if not retry:
            state.company_name_result = result
            break

    # ── Step 2: share capital ────────────────────────────────────────────
    divider("STEP 3 · SHARE CAPITAL")
    print(f"  Legal minimum: €{MINIMUM_CAPITAL:,}")
    print("  Can be deferred (paid within 10 years) or paid immediately.")
    print()

    while True:
        raw = ask(f"  Share capital amount in EUR", str(MINIMUM_CAPITAL))
        try:
            amount = float(raw.replace(",", "").replace("€", "").strip())
            break
        except ValueError:
            print("  Please enter a number, e.g. 2500")

    deferred = ask_yes_no("  Defer payment (pay later rather than at registration)?", default=False)

    while True:
        raw = ask("  Number of founders", "1")
        try:
            founder_count = int(raw)
            if founder_count >= 1:
                break
        except ValueError:
            pass
        print("  Please enter a whole number ≥ 1")

    state.capital_plan = advise_capital(amount, deferred, founder_count)
    print()
    print(state.capital_plan.report())

    # ── Step 3: virtual office ───────────────────────────────────────────
    divider("STEP 4 · VIRTUAL OFFICE & REGISTERED ADDRESS")
    print("  Every Estonian company needs a local registered address.")
    print()
    print(compare_offices())
    print()

    provider_names = [p.name for p in OFFICE_PROVIDERS]
    while True:
        choice = ask(f"  Choose a provider ({'/'.join(provider_names)})", provider_names[0])
        provider = get_provider(choice)
        if provider:
            state.virtual_office = provider
            print(f"  ✓ Selected: {provider.name}")
            print(f"    {provider.notes}")
            break
        print(f"  Unknown provider. Options: {', '.join(provider_names)}")

    # ── Step 4: payment & banking ────────────────────────────────────────
    divider("STEP 5 · BANKING & PAYMENT PROVIDERS")
    print("  You'll need a business account to receive client payments.")
    print()
    print(compare_payments())
    print()

    payment_names = [p.name for p in PAYMENT_PROVIDERS]
    while True:
        choice = ask(f"  Choose a provider ({'/'.join(payment_names)})", payment_names[0])
        match = next((p for p in PAYMENT_PROVIDERS if p.name.lower() == choice.lower()), None)
        if match:
            state.payment_provider = match
            print(f"  ✓ Selected: {match.name}")
            print(f"    {match.notes}")
            break
        print(f"  Unknown provider. Options: {', '.join(payment_names)}")

    # ── Final report ─────────────────────────────────────────────────────
    divider("FINAL REPORT")
    print()
    report = generate_report(state)
    print(report)

    save = ask_yes_no("\nSave report to ou_formation_report.txt?", default=True)
    if save:
        with open("ou_formation_report.txt", "w", encoding="utf-8") as f:
            f.write(report)
        print("  Saved to ou_formation_report.txt")
