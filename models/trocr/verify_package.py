
import sys
import json
from pathlib import Path

package_dir = Path(sys.argv[1])
test_dir = Path(sys.argv[2])

sys.path.insert(0, str(package_dir))

from trocr_inference import TamilTrOCRRecognizer

recognizer = TamilTrOCRRecognizer(
    package_dir=package_dir
)

results = []

valid_names = {
    f"test_{i:02d}" for i in range(1, 11)
}

for path in sorted(test_dir.iterdir()):

    if path.is_file() and path.stem in valid_names:

        result = recognizer.recognize(path)
        results.append(result)

        print(
            path.name,
            "|",
            result["recognized_text"],
            flush=True
        )

output_path = package_dir / "standalone_predictions.json"

output_path.write_text(
    json.dumps(
        results,
        ensure_ascii=False,
        indent=4
    ),
    encoding="utf-8"
)
