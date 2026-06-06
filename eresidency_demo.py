"""Simplified simulation of the Estonian e-Residency lifecycle.

Models the basic flow: applicant submits an application, the Police and
Border Guard Board (PPA) reviews it, a digital ID-card (with crypto keys)
is issued on approval, and the e-resident can then use it to digitally
sign documents and authenticate to e-services.
"""
from dataclasses import dataclass, field
from enum import Enum, auto
import hashlib
import secrets


class ApplicationStatus(Enum):
    SUBMITTED = auto()
    APPROVED = auto()
    REJECTED = auto()


@dataclass
class Applicant:
    full_name: str
    nationality: str
    motivation: str


@dataclass
class DigitalID:
    """Stand-in for the chip on a physical e-Residency ID-card."""
    holder: str
    _private_key: str = field(repr=False)
    public_key: str

    @classmethod
    def issue(cls, holder: str) -> "DigitalID":
        private_key = secrets.token_hex(32)
        public_key = hashlib.sha256(private_key.encode()).hexdigest()
        return cls(holder=holder, _private_key=private_key, public_key=public_key)

    def sign(self, document: str) -> str:
        """Produce a digital signature binding the holder to a document."""
        payload = f"{self._private_key}:{document}".encode()
        return hashlib.sha256(payload).hexdigest()

    def authenticate(self, challenge: str) -> str:
        """Respond to a service's login challenge, proving key ownership."""
        payload = f"{self._private_key}:{challenge}".encode()
        return hashlib.sha256(payload).hexdigest()


def verify_signature(card: DigitalID, document: str, signature: str) -> bool:
    return secrets.compare_digest(card.sign(document), signature)


def review_application(applicant: Applicant) -> ApplicationStatus:
    """Toy background-check: real PPA review covers security & criminal checks."""
    if not applicant.motivation.strip():
        return ApplicationStatus.REJECTED
    return ApplicationStatus.APPROVED


def apply_for_eresidency(applicant: Applicant) -> DigitalID | None:
    print(f"1. {applicant.full_name} submits an e-Residency application...")
    status = review_application(applicant)
    print(f"2. PPA reviews the application -> {status.name}")

    if status is not ApplicationStatus.APPROVED:
        return None

    card = DigitalID.issue(applicant.full_name)
    print(f"3. Digital ID issued. Public key: {card.public_key[:16]}...")
    return card


def demo() -> None:
    applicant = Applicant(
        full_name="Jane Doe",
        nationality="Indian",
        motivation="Run an EU-based software consultancy remotely.",
    )

    card = apply_for_eresidency(applicant)
    if card is None:
        print("Application rejected; no digital ID issued.")
        return

    print("\n--- Using the e-Residency digital ID ---")

    # Digitally sign a company registration document
    document = "Articles of Association: Jane Doe OU"
    signature = card.sign(document)
    print(f"4. Signs document '{document}'")
    print(f"   Signature: {signature[:16]}...")
    print(f"   Verification: {'valid' if verify_signature(card, document, signature) else 'invalid'}")

    # Authenticate to an e-service (e.g. online banking, e-Tax board)
    challenge = secrets.token_hex(8)
    response = card.authenticate(challenge)
    print(f"5. Authenticates to an e-service with challenge '{challenge}'")
    print(f"   Response: {response[:16]}...")


if __name__ == "__main__":
    demo()
