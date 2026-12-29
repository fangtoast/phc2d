from pathlib import Path
import pytest

from phc2d.workflows.inverse.design_diagnostics.dense_direction import allowance, batches, start, digest


IDS=[i for i in range(32) if i not in (2,11,18)]


def test_families_stay_together_and_completed_choice_is_not_repeated():
    result=batches(IDS,20261216148,4)
    assert result==batches(IDS,20261216148,4)
    assert len(result)==8 and max(map(len,result))==8
    expected={(i,a) for i in IDS for a in (3,4)}-{(9,3)}
    assert {x for batch in result for x in batch}==expected
    assert sum(map(len,result))==57
    assert all(sum(any(j==i for j,_ in batch) for batch in result)==1 for i in IDS)


def test_refuse_missing_family_and_overlarge_batch():
    with pytest.raises(ValueError):
        batches(IDS[:-1],1,4)
    with pytest.raises(ValueError):
        batches(IDS,1,5)


def test_local_cap_and_cleanup_reserve():
    budget=dict(local_minutes=960,per_mask_minutes=30)
    assert allowance(0,budget)==1800
    assert allowance(960*60-100,budget)==80
    for v in [-1, float("nan"),960*60-65]:
        with pytest.raises(ValueError):
            allowance(v,budget)


@pytest.mark.parametrize("file",["start_0.json","done_0.json","STOP.json","PAUSE"])
def test_no_restart_after_start_or_stop(tmp_path: Path,file):
    (tmp_path/"lock.json").write_text("{}")
    (tmp_path/"schedule.json").write_text('{"batches":[[]]}')
    (tmp_path/file).touch()
    with pytest.raises(ValueError):
        start(tmp_path,{},0,digest(tmp_path/"lock.json"))
    assert not list(tmp_path.glob("cell_*"))
