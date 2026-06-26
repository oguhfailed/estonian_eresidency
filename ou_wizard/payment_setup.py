"""Payment provider and banking recommendations for Estonian OÜ."""
from dataclasses import dataclass


@dataclass
class PaymentProvider:
    name: str
    type: str
    monthly_eur: float
    setup_difficulty: str
    accepts_non_eu_clients: bool
    stripe_available: bool
    iban_provided: bool
    url: str
    best_for: str
    notes: str

    def summary_line(self) -> str:
        iban = "IBAN ✓" if self.iban_provided else "IBAN ✗"
        stripe = "Stripe ✓" if self.stripe_available else "Stripe ✗"
        return (
            f"  {self.name:<12} {self.type:<10} €{self.monthly_eur:>4.0f}/mo  "
            f"{self.setup_difficulty:<8}  {iban}  {stripe}  {self.url}"
        )


PROVIDERS: list[PaymentProvider] = [
    PaymentProvider(
        name="Wise Business",
        type="Fintech",
        monthly_eur=0,
        setup_difficulty="Easy",
        accepts_non_eu_clients=True,
        stripe_available=True,
        iban_provided=True,
        url="wise.com/business",
        best_for="Freelancers and small service companies",
        notes="No monthly fee. Multi-currency. Integrates with Stripe payouts. "
              "Fast remote setup — no branch visit. Most e-residents start here.",
    ),
    PaymentProvider(
        name="Stripe",
        type="Payments",
        monthly_eur=0,
        setup_difficulty="Easy",
        accepts_non_eu_clients=True,
        stripe_available=True,
        iban_provided=False,
        url="stripe.com",
        best_for="SaaS and e-commerce",
        notes="No monthly fee; 1.5%+€0.25 per EU card transaction. "
              "Requires a verified business bank account for payouts. Pair with Wise.",
    ),
    PaymentProvider(
        name="LHV Bank",
        type="Bank",
        monthly_eur=5,
        setup_difficulty="Medium",
        accepts_non_eu_clients=True,
        stripe_available=True,
        iban_provided=True,
        url="lhv.ee",
        best_for="Companies needing a real Estonian IBAN and credibility",
        notes="Actual Estonian bank — best for B2B contracts that require an EE IBAN. "
              "Application is online but can take 2-4 weeks. English interface available.",
    ),
    PaymentProvider(
        name="Revolut Biz",
        type="Fintech",
        monthly_eur=0,
        setup_difficulty="Easy",
        accepts_non_eu_clients=True,
        stripe_available=True,
        iban_provided=True,
        url="revolut.com/business",
        best_for="Multi-currency spending and team cards",
        notes="Free tier available. Good for teams needing virtual/physical cards. "
              "IBAN is Lithuanian (LT) — some EU clients may flag this.",
    ),
]


def compare_providers() -> str:
    lines = [
        "  Provider     Type        Fee/mo   Setup     IBAN    Stripe  URL",
        "  " + "-" * 72,
    ]
    for p in PROVIDERS:
        lines.append(p.summary_line())
    lines += [
        "",
        "  Recommended stack:",
        "    Starting out        →  Wise Business (free) + Stripe for card payments",
        "    Need Estonian IBAN  →  LHV Bank + Wise for multi-currency",
        "    Team with cards     →  Revolut Business + Stripe",
        "",
        "  Note: Crypto-only or high-risk businesses face stricter KYB checks with all providers.",
    ]
    return "\n".join(lines)
