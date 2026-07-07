"""
OMNIS-WATCH V1 — Constantes de chemins
Centralise tous les chemins entre frégates pour éviter les hardcodes.
"""
from pathlib import Path

# Racine du projet
ROOT = Path(__file__).parent.parent

# Ledger
LEDGER_PATH = ROOT / "ledger.json"

# F01 — Acquisition
F01_DIR = ROOT / "F01_ACQUISITION"
F01_OUTPUT = F01_DIR / "output"
F01_SEGMENTS = F01_OUTPUT / "segments"
F01_TRACKING = F01_OUTPUT / "tracking_data.json"
F01_MANIFEST = F01_OUTPUT / "f01_manifest.json"

# F02 — Orchestration
F02_DIR = ROOT / "F02_ORCHESTRATION"
F02_OUTPUT = F02_DIR / "output"
F02_CODEX = F02_OUTPUT / "codex.json"

# F03 — Formes (Remotion)
F03_DIR = ROOT / "F03_FORMES"
F03_SRC = F03_DIR / "src"
F03_PUBLIC = F03_DIR / "public"
F03_DATA_JSON = F03_PUBLIC / "data.json"
F03_PUBLIC_SEGMENTS = F03_PUBLIC / "segments"
F03_OUTPUT = F03_DIR / "output"

# F04 — Cristallisation
F04_DIR = ROOT / "F04_CRISTALLISATION"

# F05 — Camouflage
F05_DIR = ROOT / "F05_CAMOUFLAGE"
F05_OUTPUT = F05_DIR / "output"
F05_FINAL_VIDEO = F05_OUTPUT / "youtube_short.mp4"
F05_REPORT = F05_OUTPUT / "rapport_f05.html"
