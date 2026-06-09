import hashlib
import hmac
import json
import secrets
import time

# ---------------------------------------------------------------------------
# Minimal ECDSA over secp256k1 (pure Python, no external deps)
# ---------------------------------------------------------------------------

# secp256k1 curve parameters
_P  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
_A  = 0
_B  = 7
_Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
_Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
_N  = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def _mod_inv(a, m=_P):
    return pow(a, m - 2, m)


def _point_add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    if P[0] == Q[0]:
        if P[1] != Q[1]:
            return None
        m = (3 * P[0] * P[0] + _A) * _mod_inv(2 * P[1]) % _P
    else:
        m = (Q[1] - P[1]) * _mod_inv(Q[0] - P[0]) % _P
    x = (m * m - P[0] - Q[0]) % _P
    y = (m * (P[0] - x) - P[1]) % _P
    return (x, y)


def _point_mul(k, P):
    R, Q = None, P
    while k:
        if k & 1:
            R = _point_add(R, Q)
        Q = _point_add(Q, Q)
        k >>= 1
    return R


_G = (_Gx, _Gy)


def _generate_keypair():
    private_key = secrets.randbelow(_N - 1) + 1
    public_key = _point_mul(private_key, _G)
    return private_key, public_key


def _sign(private_key: int, message: bytes):
    z = int.from_bytes(hashlib.sha256(message).digest(), "big")
    while True:
        k = secrets.randbelow(_N - 1) + 1
        R = _point_mul(k, _G)
        r = R[0] % _N
        if r == 0:
            continue
        s = (_mod_inv(k, _N) * (z + r * private_key)) % _N
        if s == 0:
            continue
        return (r, s)


def _verify(public_key, message: bytes, signature):
    r, s = signature
    if not (1 <= r < _N and 1 <= s < _N):
        return False
    z = int.from_bytes(hashlib.sha256(message).digest(), "big")
    w = _mod_inv(s, _N)
    u1 = (z * w) % _N
    u2 = (r * w) % _N
    point = _point_add(_point_mul(u1, _G), _point_mul(u2, public_key))
    if point is None:
        return False
    return point[0] % _N == r


def _pub_to_hex(public_key) -> str:
    return f"{public_key[0]:064x}{public_key[1]:064x}"


def _hex_to_pub(hex_str):
    x = int(hex_str[:64], 16)
    y = int(hex_str[64:], 16)
    return (x, y)


def _sig_to_hex(sig) -> str:
    return f"{sig[0]:064x}{sig[1]:064x}"


def _hex_to_sig(hex_str):
    r = int(hex_str[:64], 16)
    s = int(hex_str[64:], 16)
    return (r, s)


# ---------------------------------------------------------------------------
# Wallet
# ---------------------------------------------------------------------------

class Wallet:
    def __init__(self, name: str, initial_balance: float = 0.0):
        self.name = name
        self.initial_balance = initial_balance
        self._private_key, self._public_key = _generate_keypair()

    @property
    def address(self) -> str:
        pub_bytes = _pub_to_hex(self._public_key).encode()
        return hashlib.sha256(pub_bytes).hexdigest()[:20]

    @property
    def public_key_hex(self) -> str:
        return _pub_to_hex(self._public_key)

    def sign(self, data: dict) -> str:
        message = json.dumps(data, sort_keys=True).encode()
        sig = _sign(self._private_key, message)
        return _sig_to_hex(sig)

    @staticmethod
    def verify(public_key_hex: str, data: dict, signature_hex: str) -> bool:
        try:
            pub = _hex_to_pub(public_key_hex)
            message = json.dumps(data, sort_keys=True).encode()
            sig = _hex_to_sig(signature_hex)
            return _verify(pub, message, sig)
        except Exception:
            return False

    def __repr__(self):
        return f"Wallet({self.name}, address={self.address})"


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------

class Transaction:
    def __init__(self, sender_wallet: Wallet, receiver_address: str, amount: float):
        self.sender_address    = sender_wallet.address
        self.sender_public_key = sender_wallet.public_key_hex
        self.receiver_address  = receiver_address
        self.amount            = amount
        self.timestamp         = time.time()

        self._payload = {
            "sender":    self.sender_address,
            "receiver":  self.receiver_address,
            "amount":    self.amount,
            "timestamp": self.timestamp,
        }
        self.signature = sender_wallet.sign(self._payload)

    def is_valid(self) -> bool:
        return Wallet.verify(self.sender_public_key, self._payload, self.signature)

    def to_dict(self) -> dict:
        return {**self._payload, "public_key": self.sender_public_key, "signature": self.signature}


# ---------------------------------------------------------------------------
# Block
# ---------------------------------------------------------------------------

class Block:
    def __init__(self, index, data, previous_hash):
        self.index         = index
        self.timestamp     = time.time()
        self.data          = data
        self.previous_hash = previous_hash
        self.hash          = self.compute_hash()

    def compute_hash(self):
        content = json.dumps({
            "index":         self.index,
            "timestamp":     self.timestamp,
            "data":          self.data,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Blockchain
# ---------------------------------------------------------------------------

class Blockchain:
    def __init__(self):
        self.chain = [self._create_genesis_block()]
        self._initial_balances: dict[str, float] = {}

    def _create_genesis_block(self):
        return Block(0, "Genesis Block", "0")

    @property
    def last_block(self):
        return self.chain[-1]

    def register_wallet(self, wallet: Wallet):
        """Give a wallet its starting balance."""
        self._initial_balances[wallet.address] = wallet.initial_balance

    def get_balance(self, address: str) -> float:
        balance = self._initial_balances.get(address, 0.0)
        for block in self.chain[1:]:
            data = block.data
            if not isinstance(data, dict):
                continue
            if data.get("sender") == address:
                balance -= data["amount"]
            if data.get("receiver") == address:
                balance += data["amount"]
        return balance

    def add_transaction(self, transaction: Transaction):
        if not transaction.is_valid():
            raise ValueError("Rejected: invalid signature.")

        sender_balance = self.get_balance(transaction.sender_address)
        if transaction.amount <= 0:
            raise ValueError("Rejected: amount must be positive.")
        if sender_balance < transaction.amount:
            raise ValueError(
                f"Rejected: insufficient funds. "
                f"{transaction.sender_address} has {sender_balance}, "
                f"tried to send {transaction.amount}."
            )

        block = Block(len(self.chain), transaction.to_dict(), self.last_block.hash)
        self.chain.append(block)
        return block

    def print_balances(self, wallets: list):
        print("=== Balances ===")
        for w in wallets:
            print(f"  {w.name:10} ({w.address}): {self.get_balance(w.address):.2f}")
        print()

    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            cur  = self.chain[i]
            prev = self.chain[i - 1]

            if cur.hash != cur.compute_hash():
                return False
            if cur.previous_hash != prev.hash:
                return False

            data = cur.data
            if isinstance(data, dict) and "signature" in data:
                payload = {k: data[k] for k in ("sender", "receiver", "amount", "timestamp")}
                if not Wallet.verify(data["public_key"], payload, data["signature"]):
                    return False
        return True

    def __repr__(self):
        lines = []
        for block in self.chain:
            data = block.data
            if isinstance(data, dict):
                display = (
                    f"  Sender  : {data.get('sender')}\n"
                    f"  Receiver: {data.get('receiver')}\n"
                    f"  Amount  : {data.get('amount')}\n"
                    f"  Sig     : {data.get('signature','')[:40]}..."
                )
            else:
                display = f"  Data    : {data}"
            lines.append(
                f"Block #{block.index}\n"
                f"{display}\n"
                f"  Hash    : {block.hash}\n"
                f"  PrevHash: {block.previous_hash}\n"
            )
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # --- Create wallets with starting balances ---
    alice = Wallet("Alice", initial_balance=100)
    bob   = Wallet("Bob",   initial_balance=50)
    carol = Wallet("Carol", initial_balance=30)

    print("=== Wallets ===")
    print(f"Alice : {alice.address}  (starting balance: {alice.initial_balance})")
    print(f"Bob   : {bob.address}  (starting balance: {bob.initial_balance})")
    print(f"Carol : {carol.address}  (starting balance: {carol.initial_balance})\n")

    bc = Blockchain()
    bc.register_wallet(alice)
    bc.register_wallet(bob)
    bc.register_wallet(carol)

    bc.print_balances([alice, bob, carol])

    # --- Valid transactions ---
    print("Alice sends Bob 40...")
    bc.add_transaction(Transaction(alice, bob.address, 40))

    print("Bob sends Carol 30...")
    bc.add_transaction(Transaction(bob, carol.address, 30))

    print("Carol sends Alice 20...\n")
    bc.add_transaction(Transaction(carol, alice.address, 20))

    bc.print_balances([alice, bob, carol])

    print("=== Blockchain ===")
    print(bc)
    print(f"Chain valid: {bc.is_valid()}\n")

    # --- Insufficient funds ---
    print("=== Insufficient Funds Attempt ===")
    try:
        bc.add_transaction(Transaction(carol, alice.address, 9999))
    except ValueError as e:
        print(f"Transaction rejected: {e}\n")

    # --- Forged transaction ---
    print("=== Forged Transaction Attempt ===")
    forged = Transaction(alice, carol.address, 9999)
    forged._payload["sender"] = bob.address
    print(f"Forged transaction valid: {forged.is_valid()}")
