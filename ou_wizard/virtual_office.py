"""Virtual office provider comparison for Estonian OÜ."""
from dataclasses import dataclass


@dataclass
class VirtualOfficeProvider:
    name: str
    monthly_eur: float
    annual_eur: float
    includes_accounting: bool
    english_support: bool
    stripe_atlas_like: bool
    url: str
    notes: str

    def annual_total(self) -> float:
        return self.annual_eur if self.annual_eur else self.monthly_eur * 12

    def summary_line(self) -> str:
        acct = "incl. accounting" if self.includes_accounting else "address only"
        eng = "EN support" if self.english_support else "ET only"
        return (
            f"  {self.name:<14} €{self.monthly_eur:>6.0f}/mo   {acct:<22}  {eng}  {self.url}"
        )


PROVIDERS: list[VirtualOfficeProvider] = [
    VirtualOfficeProvider(
        name="Unicount",
        monthly_eur=49,
        annual_eur=490,
        includes_accounting=True,
        english_support=True,
        stripe_atlas_like=True,
        url="unicount.eu",
        notes="Most popular all-in-one for e-residents. Covers address, accounting, annual report, and state fees.",
    ),
    VirtualOfficeProvider(
        name="1Office",
        monthly_eur=35,
        annual_eur=420,
        includes_accounting=False,
        english_support=True,
        stripe_atlas_like=False,
        url="1office.co",
        notes="Solid address + mail handling. Accounting is a paid add-on. Good if you already have an accountant.",
    ),
    VirtualOfficeProvider(
        name="LeapIn",
        monthly_eur=0,
        annual_eur=0,
        includes_accounting=True,
        english_support=True,
        stripe_atlas_like=True,
        url="leapin.eu",
        notes="Free tier for simple businesses (revenue-based fee model). Backed by Transferwise alumni.",
    ),
    VirtualOfficeProvider(
        name="Xolo",
        monthly_eur=99,
        annual_eur=1068,
        includes_accounting=True,
        english_support=True,
        stripe_atlas_like=True,
        url="xolo.io",
        notes="Premium tier: full bookkeeping, invoicing platform, VAT, payroll. Best for higher-revenue businesses.",
    ),
]


def compare_providers() -> str:
    lines = [
        "  Provider       Price/mo   Scope                    Support  URL",
        "  " + "-" * 72,
    ]
    for p in PROVIDERS:
        lines.append(p.summary_line())
    lines += [
        "",
        "  Recommendation:",
        "    Solo founder, <€50k/yr  →  LeapIn (free) or Unicount (€49/mo all-in)",
        "    Multiple founders       →  Unicount or 1Office + separate accountant",
        "    High revenue / VAT reg. →  Xolo or dedicated Estonian accountant",
    ]
    return "\n".join(lines)


def get_provider(name: str) -> VirtualOfficeProvider | None:
    return next((p for p in PROVIDERS if p.name.lower() == name.lower()), None)
