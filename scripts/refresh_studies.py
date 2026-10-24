"""Developer rebuild after implementation fixes; retains previous version snapshots."""

from pathlib import Path
import shutil
import sys

from opusmith import Score
from opusmith.project import publish

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"examples"))
from compose import BUILDERS  # noqa: E402


def main():
    for style in ("progressive-house", "ambient", "rain-garden"):
        root = ROOT/"examples/projects"/style
        if style == "rain-garden":
            existing = Score.load(root/"score.json")
            fresh = BUILDERS["ambient"]()
            fresh.title = existing.title
            fresh.tracks.append(next(t for t in existing.tracks if t.id == "rain"))
            fresh.decisions += [existing.decisions[-1]]
            # Correct old absolute provenance paths; the sample bytes and licensing stay intact.
            import json
            from opusmith.model import json_write
            ledger = json.loads((root/"assets.json").read_text(encoding="utf-8"))
            for record in ledger:
                if "processing" in record:
                    record["processing"]["source"] = "assets/rain-preview.mp3"
                    record["processing"]["output"] = "assets/rain-processed.wav"
            json_write(root/"assets.json", ledger)
            shutil.copyfile(ROOT/"examples/external_texture.py", root/"source.py")
            shutil.copyfile(ROOT/"examples/compose.py", root/"composition.py")
        else:
            fresh = BUILDERS[style]()
            shutil.copyfile(ROOT/"examples/compose.py", root/"source.py")
        fresh.decisions.append("修訂同音高音符邊界：低音縮短相鄰起音，Ambient 共同音明確連結。")
        print(publish(root, fresh, request="修正 SMF 同 channel 同音高 note-off 歧義，保留音樂方向。"), flush=True)


if __name__ == "__main__":
    main()
