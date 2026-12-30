"""Labels for the lowercase identifiers in the original pilot records."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from records import LABELS

def label(value):
    return LABELS.get(value.capitalize(), value)
