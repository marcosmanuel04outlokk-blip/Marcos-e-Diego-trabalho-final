import sys
from pathlib import Path

# Allow running from project root
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from app import main  # noqa: E402

if __name__ == "__main__":
    main()
