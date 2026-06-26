"""Estonian OÜ company name validation and availability check."""
import re

RESERVED_WORDS = [
    "eesti", "riik", "riiklik", "rahvuslik", "ministeerium",
    "interpol", "euro", "euroopa", "nato", "un", "ühinenud rahvaste organisatsioon",
]

REQUIRED_SUFFIX = "OÜ"

TAKEN_NAMES = {
    "bolt oü", "transferwise oü", "pipedrive oü", "wise oü", "skype oü",
}


class NameCheckResult:
    def __init__(self, name: str):
        self.name = name
        self.issues: list[str] = []
        self.warnings: list[str] = []
        self._run_checks()

    def _run_checks(self):
        stripped = self.name.strip()

        if not stripped.upper().endswith("OÜ"):
            self.issues.append("Name must end with 'OÜ' (osaühing suffix required).")

        if len(stripped) < 3:
            self.issues.append("Name is too short (minimum 3 characters).")

        if len(stripped) > 200:
            self.issues.append("Name exceeds 200 character limit.")

        if not re.match(r"^[A-Za-zÄÖÜõäöü0-9\s\-&.,]+$", stripped):
            self.issues.append("Name contains invalid characters.")

        lower = stripped.lower()
        for word in RESERVED_WORDS:
            if word in lower:
                self.issues.append(f"Name contains restricted word: '{word}'.")

        if lower in TAKEN_NAMES:
            self.issues.append(f"'{stripped}' is already registered in the Business Register.")
        elif any(lower.split()[0] == taken.split()[0] for taken in TAKEN_NAMES):
            self.warnings.append("A company with a similar first word already exists — consider a more distinctive name.")

        if re.search(r"\d{4,}", stripped):
            self.warnings.append("Long number sequences in names can cause registration delays.")

    @property
    def available(self) -> bool:
        return len(self.issues) == 0

    def report(self) -> str:
        lines = [f"  Name: {self.name}"]
        if self.available:
            lines.append("  Status: AVAILABLE (no blocking issues found)")
        else:
            lines.append("  Status: BLOCKED")
            for issue in self.issues:
                lines.append(f"    [!] {issue}")
        for w in self.warnings:
            lines.append(f"    [~] Warning: {w}")
        lines.append("  Note: Final availability must be confirmed at ariregister.rik.ee")
        return "\n".join(lines)
