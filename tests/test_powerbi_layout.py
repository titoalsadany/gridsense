import json
from itertools import combinations
from pathlib import Path


def test_report_layout():
    pages = Path(__file__).resolve().parents[1] / "powerbi/FeederBW.Report/definition/pages"
    counts = []
    bars = []
    for page in pages.glob("*/page.json"):
        visuals = [json.loads(f.read_text(encoding="utf8"))
                   for f in page.parent.glob("visuals/*/visual.json")]
        counts.append(len(visuals))
        for a, b in combinations(visuals, 2):
            x, y = a["position"], b["position"]
            assert (x["x"] + x["width"] <= y["x"] or y["x"] + y["width"] <= x["x"]
                    or x["y"] + x["height"] <= y["y"] or y["y"] + y["height"] <= x["y"]), (
                page, a["name"], b["name"])
        for item in visuals:
            visual = item["visual"]
            if visual["visualType"] == "clusteredBarChart":
                bars.append(visual["query"]["queryState"]["Y"]["projections"][0]["queryRef"])
    assert sorted(counts) == [6, 7, 7]
    assert bars == ["Scores.Comparable loss"]
