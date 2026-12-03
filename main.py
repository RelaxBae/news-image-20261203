"""Copy the competition entry image to MAKEFUN_OUTPUT_DIR or /output."""

import os
import shutil
from pathlib import Path

source = Path(__file__).resolve().parent / "entry.png"
destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
destination.mkdir(parents=True, exist_ok=True)
output = destination / "entry.png"
shutil.copyfile(source, output)
os.chmod(output, 0o644)
