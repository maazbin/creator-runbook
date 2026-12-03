"""Read a creator's private recurring format and the current project's decisions."""
import json

import studio


def read(root, path):
    path = studio.inside(root, path)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path.name}")
    return data


def resolve(root, project=None, series_id=None):
    brief = {}
    if project:
        brief = read(root, studio.project_dir(root, project) / "brief" / "format.json")
    selected = brief.get("series", series_id)
    settings = {}
    if selected is not None:
        path = studio.inside(root, root / "formats" / (studio.check_id(selected) + ".json"))
        if not path.is_file():
            raise ValueError(f"Missing saved format: {selected}")
        settings = read(root, path)
    overrides = brief.get("overrides", {})
    if not isinstance(overrides, dict):
        raise ValueError("Project format overrides must be an object")
    return {
        "series": selected,
        "format": {**settings, **overrides},
        "inspirations": brief.get("inspirations", []),
        "sources": brief.get("sources", []),
        "project": project,
    }


def check_presenter(memory, draft):
    if draft.get("kind", "video") != "video":
        return
    settings = memory["format"]
    scenes = draft.get("scenes", [])
    for field, index in (("opening", 0), ("closing", -1)):
        if settings.get(field) == "presenter-below-evidence":
            shot = scenes[index] if scenes else {}
            if not (shot.get("presenter") and shot.get("layout") == "media" and shot.get("file")):
                raise ValueError(f"{field}: the saved series requires the presenter below source media")
