import io, json, sys, types
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin" / "server"))
import tree_watch as tw

class Stop(Exception): pass

class FakeTree:
    def __init__(self): self.calls = 0
    def snapshot(self):
        self.calls += 1
        return {"n": self.calls}
    def snap_hash(self, data): return str(data["n"])

@pytest.fixture
def clock(monkeypatch):
    """A fake clock in place of tree_watch's time; sleep advances it and stops after the given rounds."""
    state = {"now": 1000.0, "rounds": 0, "on_sleep": None}
    def sleep(s):
        state["now"] += s
        state["rounds"] -= 1
        if state["on_sleep"]: state["on_sleep"]()
        if state["rounds"] <= 0: raise Stop
    fake = types.SimpleNamespace(monotonic=lambda: state["now"], time=lambda: state["now"], sleep=sleep)
    monkeypatch.setattr(tw, "time", fake)
    monkeypatch.setattr(tw, "TREE", FakeTree())
    monkeypatch.setattr(tw, "STATE", {"data": None, "hash": None, "version": 0, "taken": None})
    monkeypatch.setattr(tw, "DEMAND", {"last": None})
    return state

def run(state, rounds):
    state["rounds"] = rounds
    with pytest.raises(Stop): tw.updater()

def test_without_demand_only_the_startup_snapshot_is_taken(clock):
    run(clock, 60)
    assert tw.TREE.calls == 1 and tw.STATE["data"] == {"n": 1}

def test_demand_resumes_the_one_second_cadence_and_lapses_after_thirty_seconds(clock):
    tw.demand()
    run(clock, 10)
    assert tw.TREE.calls == 10
    run(clock, 60)
    assert tw.TREE.calls == 10 + 20

def test_an_open_stream_keeps_the_updater_going(clock):
    clock["on_sleep"] = tw.demand
    run(clock, 100)
    assert tw.TREE.calls == 100

class Fake(tw.Handler):
    def __init__(self, path):
        self.path, self.wfile, self.sent = path, io.BytesIO(), []
    def send_response(self, code): self.sent.append(code)
    def send_header(self, *a): pass
    def end_headers(self): pass

def get_data():
    h = Fake("/data")
    h.do_GET()
    return json.loads(h.wfile.getvalue())

def test_a_data_request_on_stale_state_snapshots_first(clock):
    run(clock, 1)
    clock["now"] += 120
    assert get_data() == {"n": 2}
    assert tw.TREE.calls == 2 and tw.wanted()

def test_a_data_request_on_fresh_state_is_served_as_is(clock):
    run(clock, 1)
    clock["now"] += 0.5
    assert get_data() == {"n": 1}
    assert tw.TREE.calls == 1

def test_a_data_request_before_any_snapshot_takes_one(clock):
    assert get_data() == {"n": 1}
