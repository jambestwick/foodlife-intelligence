"""Run against the V1.0 server; capture genuine browser screenshots."""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from foodlife.domain import MODES, get_sample

def main():
    output = ROOT / "evidence"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "demo.sqlite3"
        server = subprocess.Popen([sys.executable,str(ROOT/"start.py"),"--db",str(db),"--port","8765","--no-browser"], cwd=ROOT)
        try:
            for _ in range(50):
                try:
                    with urlopen("http://127.0.0.1:8765/health",timeout=2): break
                except OSError: time.sleep(.2)
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                context = browser.new_context(viewport={"width":1400,"height":1000},device_scale_factor=1)
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                base = "http://127.0.0.1:8765"
                for index,mode in enumerate(MODES,1):
                    page.goto(base+"/?mode="+mode)
                    page.locator("#visual-editor input").first.wait_for()
                    page.screenshot(path=str(output/f"{index:02}-{mode}-input.png"),full_page=False)
                    page.get_by_role("button",name="执行分析并保存").click()
                    page.get_by_text("分析完成，输入和结果已保存",exact=False).wait_for()
                    page.screenshot(path=str(output/f"{index:02}-{mode}-result.png"),full_page=False)
                    with page.expect_download() as event:
                        page.get_by_role("link",name="导出完整报告 JSON").click()
                    assert json.loads(event.value.path().read_text())["mode"] == mode
                mode = next(iter(MODES))
                page.goto(base+"/?mode="+mode)
                sample = json.dumps(get_sample(mode),ensure_ascii=False).encode("utf-8")
                page.locator("#data-file").set_input_files({"name":"demo.json","mimeType":"application/json","buffer":sample})
                page.get_by_text("已导入 demo.json").wait_for()
                page.locator("#visual-editor input").first.wait_for()
                page.get_by_role("button",name="执行分析并保存").click()
                page.get_by_text("分析完成，输入和结果已保存",exact=False).wait_for()
                assert "用户导入/编辑" in page.locator("main").inner_text()
                page.goto(base+"/history")
                assert page.locator("tbody tr").count() == len(MODES)+1
                page.screenshot(path=str(output/"history.png"))
                page.goto(base+"/guide")
                page.screenshot(path=str(output/"guide.png"))
                assert not errors, errors
                browser.close()
            print("BROWSER_ACCEPTANCE_OK",flush=True)
        finally:
            server.terminate()
            server.wait(timeout=10)

if __name__ == "__main__":
    main()
