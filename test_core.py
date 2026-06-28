import json
import unittest

from electrum_keydump import core


def make_wallet():
    return {
        "seed_version": 13,
        "wallet_type": "standard",
        "keystore": {
            "type": "bip32",
            "seed": "laboratory demo seed words alpha beta gamma",
            "encrypted": False,
            "keys": [{"path": "m/0'", "key_ref": "a1b2c3d4e5f60708"}],
        },
    }


class ElectrumKeydumpTests(unittest.TestCase):
