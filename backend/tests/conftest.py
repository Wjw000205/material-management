import os
import sys
from pathlib import Path


os.environ["NEW_MATERIAL_USE_MEMORY"] = "1"

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))
