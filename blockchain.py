import hashlib
import json
import time


class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_content = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(block_content.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self._create_genesis_block()]

    def _create_genesis_block(self):
        return Block(0, "Genesis Block", "0")

    @property
    def last_block(self):
        return self.chain[-1]

    def add_block(self, data):
        block = Block(len(self.chain), data, self.last_block.hash)
        self.chain.append(block)
        return block

    def is_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True

    def __repr__(self):
        lines = []
        for block in self.chain:
            lines.append(
                f"Block #{block.index}\n"
                f"  Data     : {block.data}\n"
                f"  Hash     : {block.hash}\n"
                f"  Prev Hash: {block.previous_hash}\n"
            )
        return "\n".join(lines)


if __name__ == "__main__":
    bc = Blockchain()

    bc.add_block({"sender": "Alice", "receiver": "Bob", "amount": 50})
    bc.add_block({"sender": "Bob", "receiver": "Carol", "amount": 25})
    bc.add_block({"sender": "Carol", "receiver": "Alice", "amount": 10})

    print(bc)
    print(f"Chain valid: {bc.is_valid()}")

    # Tamper with a block and show validation catches it
    print("\n--- Tampering with Block #1 ---")
    bc.chain[1].data = {"sender": "Alice", "receiver": "Bob", "amount": 9999}
    print(f"Chain valid after tampering: {bc.is_valid()}")
