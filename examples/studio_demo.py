"""Create the Last Train walkthrough from the repository's public example."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/creator-runbook/scripts"))
import channels
import studio


def install(desk):
    root = desk.expanduser().resolve()
    assets = ROOT / "examples/last-train"
    with closing(channels.connect(root)) as db, channels.transaction(db):
        key = studio.create(
            db,
            root,
            "last-train",
            "Last Train",
            "A paper plane misses the last train. A wordless animated short.",
            "Review",
        )
        folder = studio.project_dir(root, key)
        shutil.copyfile(assets / "contact.jpg", folder / "production/cover.jpg")
        shutil.copyfile(assets / "film.mp4", folder / "production/master.mp4")
        shutil.copyfile(assets / "consistency.md", folder / "brief/consistency.md")
        shutil.copyfile(assets / "README.md", folder / "script/shot-plan.md")
        packets = [
            (
                "YouTube",
                "Video",
                "In review",
                "A paper plane misses the last train",
                "Follow the paper plane from the closing doors to the last carriage.",
            ),
            (
                "Instagram",
                "Image",
                "Draft",
                "",
                "The train has gone. Where did the paper plane land?",
            ),
            (
                "LinkedIn",
                "Text",
                "Draft",
                "",
                "We checked the near miss on mute. If the plane overlaps the open door, the shot tells the opposite story. Watch the last frame before the doors meet.",
            ),
            (
                "X",
                "Text",
                "Draft",
                "",
                "A six-second animation check: mute the shot and watch the moment the door closes. Can you tell which side the plane is on?",
            ),
        ]
        for platform, kind, status, title, body in packets:
            packet = folder / "release" / platform.lower()
            packet.mkdir()
            (packet / "platform.json").write_text(
                json.dumps(
                    dict(platform=platform, kind=kind, status=status, title=title)
                ),
                encoding="utf8",
            )
            (packet / "post.txt").write_text(body, encoding="utf8")
        shutil.copyfile(assets / "contact.jpg", folder / "release/instagram/still.jpg")
        video = folder / "release/youtube"
        (video / "variants").mkdir()
        shutil.copyfile(assets / "film.mp4", video / "Video.mp4")
        shutil.copyfile(assets / "door.jpg", video / "Cover.jpg")
        shutil.copyfile(assets / "door.jpg", video / "variants/Cover-A.jpg")
        shutil.copyfile(assets / "roof.jpg", video / "variants/Cover-B.jpg")
        pair = dict(
            field="title", lead="A", suggested="A",
            compare="package",
            plan=dict(hypothesis="A leaves the landing open. More people may want to watch the attempt.",
                      metric="First choice after seeing both options in alternating order",
                      denominator="All ten invited viewers, including undecided responses",
                      window="One private preview before release",
                      decision="Use the preferred pair if seven agree. Otherwise keep the editorial lead."),
            note="A leaves the landing a mystery. Ask which frame makes viewers want to see the next shot.",
            A=dict(text=packets[0][3], image="variants/Cover-A.jpg", frame=4.2,
                   alt="A paper plane dives past the lit train door."),
            B=dict(text="How did a paper plane catch a train with the doors shut?",
                   image="variants/Cover-B.jpg", frame=14.2,
                   alt="The folded passenger rides on the roof of the last carriage."),
        )
        (video / "title.txt").write_text(pair["A"]["text"] + "\n", encoding="utf8")
        (video / "release.json").write_text(
            json.dumps(dict(surface="Shorts", variants=pair), indent=2), encoding="utf8"
        )
        studio.add_review(
            db,
            key,
            "Whole project",
            "Next experiment",
            "Walkthrough example: play the door closing on mute and ask a viewer which side the plane is on.",
        )
    print(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desk", required=True, type=Path)
    install(parser.parse_args().desk)
