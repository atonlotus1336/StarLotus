"""Check repository-relative executable references in published onboarding guides."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ("docs/SMALL-MODEL-START.md", "modules/reasoning-shapes/README.md",
          "installer/coverage/DECLARED-COVERAGE.md")
ASSET = re.compile(r"(?<![\w/])(?:modules|installer|tools)/[\w./-]+\.(?:py|ps1|sh|jsonl?)\b")


def check(root):
    errors = []
    for name in GUIDES:
        text = (root / name).read_text(encoding="utf8").replace("\\", "/")
        for path in sorted(set(ASSET.findall(text))):
            if ".." in Path(path).parts or not (root / path).is_file():
                errors.append(f"{name} references unavailable asset {path}")
        if name == GUIDES[0] and "modules/benchmarks/repair_trial.py" not in text:
            errors.append("Missing repair replay instructions")
        if "every answer it committed to was correct" in text:
            errors.append(f"{name} contains the retired accuracy claim")
    return errors


if __name__ == "__main__":
    errors = check(ROOT)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Checked published guide assets")
