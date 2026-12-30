"""Keep the published JSONL identifiers and random seeds stable across renames."""
import json

LABELS = {
    "Same group": "Equivalence",
    "Order": "Strict order",
    "Counting": "Successor",
    "Seating": "Spatial alignment",
    "Pretraining": "Memory",
    "In-context": "Context",
}
ORIGINAL = {label: key for key, label in LABELS.items()}


def _translate(row, names):
    """Translate metadata only. Never substitute strings inside a prompt or answer."""
    result = row.copy()
    for field in ("con", "src"):
        if field in row:
            result[field] = names.get(row[field], row[field])
    if "id" in row:
        key = list(row["id"])
        key[1] = names.get(key[1], key[1])
        if len(key) == 5:  # The source comparison also indexes the source of evidence.
            key[3] = names.get(key[3], key[3])
        result["id"] = key
    return result


def decode(line):
    return _translate(json.loads(line), LABELS)


def encode(row, **kwargs):
    return json.dumps(_translate(row, ORIGINAL), **kwargs)
