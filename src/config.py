from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INCOMING = DATA / "incoming"
CONTROL = DATA / "control"
RAW = DATA / "raw"
CLEAN = DATA / "clean"
MART = DATA / "mart"

LIMITS = {
    "moisture": (0.0, 100.0),
    "temperature": (-50.0, 60.0),
    "milk_kg": (0.0, 40.0),
}

SIGMA_K = 3

K_R = 3
K_RES = 0.2
K_C = 4
