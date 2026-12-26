"""Dependency-free install / real HTTP / persistence acceptance tests."""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from foodlife.domain import MODES, get_sample, calculate

class ReleaseTests(unittest.TestCase):
    def test_install_and_run(self):
        with tempfile.TemporaryDirectory() as work:
            target=Path(work)/"install"
            subprocess.run([sys.executable,str(ROOT/"start.py"),"--install-dir",str(target),"--install-only"],check=True)
            self.assertTrue((target/"start.py").exists())
            with socket.socket() as s:
                s.bind(("127.0.0.1",0))
                port=s.getsockname()[1]
            base=f"http://127.0.0.1:{port}"
            def start():
                return subprocess.Popen([sys.executable,str(target/"start.py"),"--port",str(port),"--no-browser"],
                                        cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            def fetch(path,fields=None,origin=None):
                data=urlencode(fields).encode() if fields is not None else None
                headers={"Origin":origin} if origin else {}
                with urlopen(Request(base+path,data=data,headers=headers),timeout=5) as response:
                    return response.status,response.read().decode()
            def wait_ready():
                for _ in range(80):
                    try:
                        status,text=fetch("/health")
                        if status==200:
                            self.assertEqual(json.loads(text)["version"],"1.0.0")
                            return
                    except (URLError,OSError):
                        time.sleep(.1)
                self.fail("server failed to start")
            p=start()
            try:
                wait_ready()
                ids=[]
                for mode in MODES:
                    status,page=fetch("/?mode="+mode)
                    self.assertEqual(status,200)
                    self.assertIn("执行分析并保存",page)
                    self.assertEqual(json.loads(fetch("/sample?mode="+mode)[1]),get_sample(mode))
                    status,page=fetch("/analyze",{"mode":mode,"input":json.dumps(get_sample(mode)),"source":"sample"})
                    self.assertIn("分析完成",page)
                    ident=int(re.search(r"分析报告 #(\d+)",page).group(1));ids.append(ident)
                    report=json.loads(fetch("/export?id="+str(ident))[1])
                    self.assertEqual(report["input"],get_sample(mode))
                    self.assertEqual(report["result"],calculate(mode,get_sample(mode)))
                    self.assertEqual(report["origin"],"模拟示例")
                    self.assertIn("业务数据",fetch("/reuse?id="+str(ident))[1])
                mode=next(iter(MODES))
                with self.assertRaises(HTTPError) as caught:
                    fetch("/analyze",{"mode":mode,"input":"{}","source":"edited"})
                self.assertEqual(caught.exception.code,400)
                self.assertIn("输入校验失败",caught.exception.read().decode())
                with self.assertRaises(HTTPError) as caught:
                    fetch("/analyze",{"mode":mode,"input":json.dumps(get_sample(mode)),"source":"edited"},"https://example.org")
                self.assertEqual(caught.exception.code,403)
                status,page=fetch("/history")
                self.assertIn(f"#{ids[-1]}",page)
                self.assertNotIn(f"/report?id={ids[-1]+1}\"",page)
                self.assertIn("操作说明",fetch("/guide")[1])
                # Store input and computed result must survive process restart.
            finally:
                p.terminate();p.wait(timeout=10)
            p=start()
            try:
                wait_ready()
                for ident in ids:
                    self.assertEqual(json.loads(fetch("/export?id="+str(ident))[1])["id"],ident)
                page=fetch("/report?id="+str(ids[0]))[1]
                token=re.search(r'name="token" value="([^"]+)"',page).group(1)
                fetch("/delete",{"id":ids[0],"token":token})
                with self.assertRaises(HTTPError) as caught:
                    fetch("/export?id="+str(ids[0]))
                self.assertEqual(caught.exception.code,404)
                self.assertTrue((target/"data"/"workbench.sqlite3").is_file())
            finally:
                p.terminate();p.wait(timeout=10)

    def test_domain_examples(self):
        for mode in MODES:
            value=calculate(mode,get_sample(mode))
            self.assertTrue(value)
            json.dumps(value,allow_nan=False)

if __name__=="__main__":
    unittest.main(verbosity=2)
