"""Regenerate the portable FeederBW Power BI project from saved evaluation scores."""

import base64, json, hashlib, csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = root / "results/independent_validation/scores.csv"
out = root / "powerbi"
report = "FeederBW.Report/"
model = "FeederBW.SemanticModel/"
base = report + "definition/"
url = "https://developer.microsoft.com/json-schemas/fabric/item/"


def write(path, obj, schema=None):
    f = out / path
    f.parent.mkdir(parents=True, exist_ok=True)
    if schema:
        obj = {"$schema": url + schema + "/schema.json", **obj}
    f.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


write(
    "FeederBW.pbip",
    dict(
        version="1.0",
        artifacts=[dict(report=dict(path=report[:-1]))],
        settings=dict(enableAutoRecovery=True),
    ),
    None,
)
write(
    report + "definition.pbir",
    dict(version="4.0", datasetReference=dict(byPath=dict(path="../" + model[:-1]))),
    "report/definitionProperties/2.0.0",
)
write(model + "definition.pbism", dict(version="1.0", settings={}))
fields = [
    "Feeder",
    "Window",
    "Days",
    "Method",
    "Training",
    "Calibration",
    "Intervals",
    "Loss",
    "Covered",
    "Scale",
    "Bias",
]
types = [
    "string",
    "string",
    "int64",
    "string",
    "int64",
    "int64",
    "int64",
    "double",
    "double",
    "double",
    "double",
]
raw = src.read_text(encoding='utf8').encode('utf8')
assert len(list(csv.DictReader(raw.decode().splitlines()))) == 408
encoded = base64.b64encode(raw).decode()
chunks = ", ".join(
    '"' + encoded[i : i + 12000] + '"' for i in range(0, len(encoded), 12000)
)
query = [
    "let",
    "    Bytes = Binary.FromText(Text.Combine({"
    + chunks
    + "}), BinaryEncoding.Base64),",
    '    Rows = Table.Skip(Csv.Document(Bytes, [Delimiter=",", Encoding=65001, Columns=11]),1),',
    "    Named = Table.FromRows(Table.ToRows(Rows), {"
    + ", ".join('"' + f + '"' for f in fields)
    + "}),",
    "    Typed = Table.TransformColumnTypes(Named, {"
    + ", ".join(
        '{"'
        + f
        + '", '
        + dict(int64="Int64.Type", double="type number", string="type text")[t]
        + "}"
        for f, t in zip(fields, types)
    )
    + '}, "en-US"),',
    '    Labels = Table.TransformColumns(Typed, {{"Feeder", each Text.PadStart(_,3,"0"), type text}, {"Window", each if _ = "2024-04-01" then "April 2024" else if _ = "2024-07-01" then "July 2024" else if _ = "2024-10-01" then "October 2024" else "January 2025", type text}, {"Method", each if _ = "hybrid" then "PWCF + tree" else if _ = "tree" then "Tree" else _, type text}})',
    "in",
    "    Labels",
]
columns = [
    dict(
        name=f,
        dataType=t,
        sourceColumn=f,
        summarizeBy="none",
        isHidden=f not in fields[:4],
    )
    for f, t in zip(fields, types)
]
metrics = {
    "Study coverage warning": ('"Target missed"', ""),
    "Worst coverage": ("MIN(Scores[Covered])", "0.00%"),
    "Periods below 97%": ("COUNTROWS(FILTER(Scores, Scores[Covered] < 0.97))", "0"),
    "Comparable loss": ('IF(HASONEVALUE(Scores[Days]), [Scaled loss], CALCULATE([Scaled loss], Scores[Days] = 90))','0.0000'),
    "Test intervals": ('IF(HASONEVALUE(Scores[Days]) && HASONEVALUE(Scores[Method]), SUM(Scores[Intervals]))','#,0'),
    "Mean absolute kW": ('AVERAGE(Scores[Scale])','0.00'),
    "Loss in kW": ('AVERAGE(Scores[Loss])','0.0000'),
    "Scaled loss": (
        "AVERAGEX(VALUES(Scores[Feeder]), CALCULATE(AVERAGEX(Scores, DIVIDE(100 * Scores[Loss], Scores[Scale]))))",
        "0.0000",
    ),
    "Coverage": ("AVERAGEX(VALUES(Scores[Feeder]), CALCULATE(AVERAGE(Scores[Covered])))", "0.00%"),
    "Feeders": ("DISTINCTCOUNT(Scores[Feeder])", "0"),
    "Target": ("0.98", "0%"),
    "Gap to target": ("[Coverage] - [Target]", "0.00%;-0.00%;0.00%"),
}
measures = [dict(name=k, expression=e, formatString=f) for k, (e, f) in metrics.items()]
table = dict(
    name="Scores",
    columns=columns,
    measures=measures,
    partitions=[
        dict(name="Scores", mode="import", source=dict(type="m", expression=query))
    ],
)
write(
    model + "model.bim",
    dict(
        name="FeederBW",
        compatibilityLevel=1567,
        model=dict(
            culture="en-US",
            defaultPowerBIDataSourceVersion="powerBI_V3",
            sourceQueryCulture="en-US",
            tables=[table],
        ),
    ),
)


def definition(path, obj, kind, v):
    write(base + path, obj, "report/definition/" + kind + "/" + v)


definition("version.json", {"version": "2.0.0"}, "versionMetadata", "1.0.0")
definition(
    "report.json",
    dict(
        themeCollection=dict(
            baseTheme=dict(
                name="CY24SU10", reportVersionAtImport="5.59", type="SharedResources"
            )
        )
    ),
    "report",
    "2.1.0",
)


def key(s):
    return hashlib.sha1(s.encode()).hexdigest()[:20]


generated = set()

pages = [
    "01   History and forecast quality",
    "02   Feeder comparison",
    "03   Evaluation records",
]
ids = list(map(key, pages))
definition(
    "pages/pages.json",
    dict(pageOrder=ids, activePageName=ids[0]),
    "pagesMetadata",
    "1.0.0",
)


def field(k):
    return {
        "Measure" if k in metrics else "Column": dict(
            Expression=dict(SourceRef=dict(Entity="Scores")), Property=k
        )
    }


def lit(v):
    return dict(expr=dict(Literal=dict(Value=v)))


def visual(title, typ, pos, **roles):
    name = key(page + title)
    generated.add(out / base / folder / "visuals" / name / "visual.json")
    state = {
        role: dict(
            projections=[dict(field=field(k), queryRef="Scores." + k) for k in keys]
        )
        for role, keys in roles.items()
    }
    container = dict(
        title=[
            dict(
                properties=dict(
                    show=lit("true"), text=lit("'" + title + "'"), fontSize=lit("13D")
                )
            )
        ]
    )
    obj = dict(
        visualType=typ, query=dict(queryState=state), visualContainerObjects=container
    )
    if typ == "lineChart":
        obj["query"]["sortDefinition"] = dict(
            sort=[dict(field=field("Days"), direction="Ascending")]
        )
    definition(
        folder + "visuals/" + name + "/visual.json",
        dict(
            name=name,
            position=dict(
                x=pos[0],
                y=pos[1],
                width=pos[2],
                height=pos[3],
                z=pos[1] + pos[0],
                tabOrder=pos[1] + pos[0],
            ),
            visual=obj,
        ),
        "visualContainer",
        "2.1.0",
    )


for n, page in enumerate(ids):
    folder = "pages/" + page + "/"
    definition(
        folder + "page.json",
        dict(
            name=page,
            displayName=pages[n],
            displayOption="FitToPage",
            height=720,
            width=1280,
        ),
        "page",
        "2.0.0",
    )
    visual("Study-wide limit / 90-day hybrid coverage 97.01%; worst 84.78%; target 98%", "card", (20, 0, 1240, 85), Values=["Study coverage warning"])
    visual("Test window", "slicer", (20, 100, 260, 130), Values=["Window"])
    visual("Method", "slicer", (296, 100, 264, 130), Values=["Method"])
    visual(
        "Feeder ID" if n != 1 else "Days of history",
        "slicer",
        (576, 100, 384, 130),
        Values=["Feeder" if n != 1 else "Days"],
    )
    visual("German LV feeders", "card", (976, 100, 284, 130), Values=["Feeders"])
    if n == 0:
        visual(
            "Scaled loss by days of history   /   Lower is better",
            "lineChart",
            (20, 245, 700, 455),
            Category=["Days"],
            Series=["Method"],
            Y=["Scaled loss"],
        )
        visual(
            "Upper forecast coverage   /   Target 98%",
            "lineChart",
            (740, 245, 520, 455),
            Category=["Days"],
            Series=["Method"],
            Y=["Coverage"],
        )
    elif n == 1:
        visual(
            "Scaled loss / 90 days unless one duration selected",
            "clusteredBarChart",
            (20, 245, 720, 455),
            Category=["Feeder"],
            Series=["Method"],
            Y=["Comparable loss"],
        )
        visual(
            "Coverage by method and feeder",
            "tableEx",
            (760, 245, 500, 455),
            Values=["Feeder", "Method", "Days", "Coverage", "Gap to target", "Worst coverage"],
        )
    else:
        visual(
            "FeederBW   /   14-day evaluation windows   /   Coverage target 98%",
            "tableEx",
            (20, 245, 1240, 455),
            Values=[
                "Feeder",
                "Window",
                "Days",
                "Method",
                "Scaled loss",
                "Coverage",
                "Gap to target",
                "Test intervals",
                "Mean absolute kW",
                "Loss in kW",
            ],
        )

# Remove obsolete generated definitions so renamed visuals cannot overlap.
for old in (out / base / "pages").glob("*/visuals/*/visual.json"):
    if old not in generated:
        old.unlink()
