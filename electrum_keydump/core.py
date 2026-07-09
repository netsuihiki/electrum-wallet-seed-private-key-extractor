"""Wallet container parser, path validator and redacting serializers."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

PATH_SEGMENT = re.compile(r"^(\d+)(')?$")
MASK = "[redacted]"


