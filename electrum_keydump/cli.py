"""Command line interface for Electrum wallet structure auditing."""

import argparse
import getpass
import json
import sys
from pathlib import Path

from . import __version__, core


def build_parser():
    parser = argparse.ArgumentParser(
