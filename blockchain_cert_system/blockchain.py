import hashlib
import json
import time
from datetime import datetime


class Block:
    def __init__(self, index, timestamp, data, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty=2):
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()
        return self.hash

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash
        }


class Blockchain:
    def __init__(self):
        self.chain = []
        self.difficulty = 2
        self.pending_certificates = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(0, str(datetime.utcnow()), {
            "message": "Genesis Block - Academic Certificate Blockchain",
            "system": "Decentralized Certificate Verification System"
        }, "0")
        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        return self.chain[-1]

    def add_certificate(self, certificate_data):
        """Add a certificate to the blockchain"""
        new_block = Block(
            index=len(self.chain),
            timestamp=str(datetime.utcnow()),
            data=certificate_data,
            previous_hash=self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block.hash

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.calculate_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True

    def find_certificate(self, cert_hash):
        """Find a certificate block by its hash"""
        for block in self.chain:
            if block.hash == cert_hash:
                return block.to_dict()
            if isinstance(block.data, dict):
                if block.data.get("certificate_id") == cert_hash:
                    return block.to_dict()
        return None

    def find_certificate_by_id(self, certificate_id):
        """Find certificate by certificate_id stored in block data"""
        for block in self.chain:
            if isinstance(block.data, dict):
                if block.data.get("certificate_id") == certificate_id:
                    return block.to_dict()
        return None

    def get_all_certificates(self):
        """Get all certificates from the blockchain"""
        certs = []
        for block in self.chain[1:]:  # Skip genesis
            if isinstance(block.data, dict) and block.data.get("type") == "certificate":
                certs.append(block.to_dict())
        return certs

    def get_chain_info(self):
        return {
            "length": len(self.chain),
            "is_valid": self.is_chain_valid(),
            "blocks": [b.to_dict() for b in self.chain]
        }

    def generate_certificate_hash(self, cert_data):
        """Generate a unique hash for a certificate"""
        cert_string = json.dumps(cert_data, sort_keys=True)
        return hashlib.sha256(cert_string.encode()).hexdigest()


# Singleton blockchain instance
blockchain_instance = Blockchain()


def get_blockchain():
    return blockchain_instance
