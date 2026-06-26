"""Estonian OÜ share capital rules and advisor."""
from dataclasses import dataclass

MINIMUM_CAPITAL = 2500  # EUR


@dataclass
class ShareCapitalPlan:
    amount: float
    deferred: bool
    founder_count: int

    def per_founder(self) -> float:
        return self.amount / self.founder_count

    def report(self) -> str:
        lines = [
            f"  Total share capital : €{self.amount:,.2f}",
            f"  Founders            : {self.founder_count}",
            f"  Per founder         : €{self.per_founder():,.2f}",
        ]
        if self.deferred:
            lines += [
                "  Payment method      : DEFERRED (allowed under Estonian law)",
                "  Requirement         : Capital must be paid in within 10 years,",
                "                        or before paying dividends / increasing capital.",
                "  Practical note      : Most banks/payment providers require paid-in",
                "                        capital before opening a business account.",
            ]
        else:
            lines += [
                "  Payment method      : IMMEDIATE (paid in full at registration)",
                "  Practical note      : Simplest path — no follow-up obligations.",
            ]

        if self.amount < MINIMUM_CAPITAL:
            lines.append(f"  [!] Amount is below the €{MINIMUM_CAPITAL:,} legal minimum.")
        elif self.amount == MINIMUM_CAPITAL:
            lines.append("  [~] This is the statutory minimum. Fine for most service companies.")
        else:
            lines.append("  [✓] Capital exceeds the minimum — good for credibility with banks.")

        return "\n".join(lines)


def advise_capital(amount: float, deferred: bool, founder_count: int) -> ShareCapitalPlan:
    return ShareCapitalPlan(amount=amount, deferred=deferred, founder_count=founder_count)
