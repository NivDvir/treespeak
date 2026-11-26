import ctypes, importlib, sys, types

import pytest
import tree_watch

@pytest.fixture
def windows(tmp_path, monkeypatch):
    monkeypatch.delenv("TREESPEAK_BROWSER", raising=False)
    monkeypatch.setattr(tree_watch.platform, "system", lambda: "Windows")
    roots = {}
    for var in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
        roots[var] = tmp_path / var
        roots[var].mkdir()
        monkeypatch.setenv(var, str(roots[var]))
    return roots

def plant(root, *parts):
    path = root.joinpath(*parts)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"")
    return str(path)

def test_chrome_is_found_under_program_files(windows):
    chrome = plant(windows["ProgramFiles(x86)"], "Google", "Chrome", "Application", "chrome.exe")
    plant(windows["ProgramFiles"], "Microsoft", "Edge", "Application", "msedge.exe")
    assert tree_watch.find_browser() == chrome

def test_edge_stands_in_when_chrome_is_absent(windows):
    edge = plant(windows["LocalAppData"], "Microsoft", "Edge", "Application", "msedge.exe")
    assert tree_watch.find_browser() == edge

class Kernel32:
    def __init__(self, handle, wait):
        self.handle, self.wait, self.closed = handle, wait, []
    def OpenProcess(self, access, inherit, pid):
        assert access == 0x100000
        return self.handle
    def WaitForSingleObject(self, handle, ms):
        return self.wait
    def CloseHandle(self, handle):
        self.closed.append(handle)

@pytest.fixture
def tree_mcp(monkeypatch):
    fastmcp = types.ModuleType("mcp.server.fastmcp")
    fastmcp.FastMCP = lambda name: type("Stub", (), {"tool": lambda self, **kw: (lambda f: f)})()
    mcp_types = types.ModuleType("mcp.types")
    mcp_types.ToolAnnotations = lambda **kw: kw
    for name, module in (("mcp", types.ModuleType("mcp")), ("mcp.server", types.ModuleType("mcp.server")),
                         ("mcp.server.fastmcp", fastmcp), ("mcp.types", mcp_types)):
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.delitem(sys.modules, "tree_mcp", raising=False)
    yield importlib.import_module("tree_mcp")
    sys.modules.pop("tree_mcp", None)

@pytest.mark.parametrize("handle, wait, expected", [(1, 0x102, True), (1, 0, False), (0, 0x102, False)])
def test_liveness_on_windows_never_signals(tree_mcp, monkeypatch, handle, wait, expected):
    kernel32 = Kernel32(handle, wait)
    monkeypatch.setattr(ctypes, "windll", type("WinDLL", (), {"kernel32": kernel32})(), raising=False)
    monkeypatch.setattr(tree_mcp.os, "name", "nt")
    monkeypatch.setattr(tree_mcp.os, "kill", lambda *a: pytest.fail("os.kill on Windows"))
    assert tree_mcp.alive(4242) is expected
    assert kernel32.closed == ([handle] if handle else [])
