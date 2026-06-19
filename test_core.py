import json
import unittest

from electrum_keydump import core


def make_wallet():
    return {
        "seed_version": 13,
        "wallet_type": "standard",
