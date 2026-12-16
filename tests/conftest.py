import os
from pathlib import Path

import pytest

_raw = os.environ.get("GRIDFORM_DATA")
requires_gridform = pytest.mark.skipif(
    not (_raw and Path(_raw).is_dir()), reason="GRIDFORM_DATA not set")
