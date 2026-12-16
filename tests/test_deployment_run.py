from test_suite_runner_wpuq import split_file, write_config, loader
from gridsense.suite import runner


def test_deployment_run(tmp_path, split_file):
    cfg = write_config(tmp_path/"study.toml", deployment="true",
                       models='["pwcf","persistence"]', horizons_min="[15, 60]")
    m = runner.run(cfg, tmp_path, wpuq_loader=loader)
    assert m["dataset_cards"]["wpuq"]["windows"]["tiny"]["homes"] == ["SFH3","SFH4"]
    for row in m["rows"]:
        if row["target"]=="transformer":
            assert len(row["events"]["deployment"])==3
            if row["horizon_min"]==15:
                assert row["events"]["deployment"]["0.99"]["timing"]["0"]["early"] == 0
    text = (tmp_path/"wpuq_fake"/"README.md").read_text(encoding="utf8")
    assert "Deployment clock" in text and "whole calendar years" not in text
