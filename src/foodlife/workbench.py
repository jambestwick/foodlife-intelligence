"""Local single-user workbench. No mandatory third-party dependencies."""
from __future__ import annotations

import argparse
import html
import json
import os
import secrets
import sqlite3
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .domain import TITLE, SHORT, DESCRIPTION, MODES, get_sample, calculate

VERSION = "1.0.0"
MAX_INPUT = 2 * 1024 * 1024
ORIGINS = ("模拟示例", "用户导入/编辑（来源待核验）")
LABELS = {
    "sensor":"测点", "baseline_kpa":"基准压力 kPa", "observed_kpa":"实测压力 kPa",
    "drop_kpa":"压降 kPa", "pipe_id":"管段", "triage_score_kpa":"排查评分 kPa",
    "supporting_sensors":"支持测点", "candidate":"候选位置", "similarity":"相似度",
    "sensor_count":"测点数", "package_id":"工作包", "planned_quantity":"计划量",
    "verified_quantity":"验收量", "progress_ratio":"完成比例", "variance_ratio":"相对偏差",
    "over_plan":"超计划", "weighted_delay":"加权延迟", "open_by_severity":"未关闭问题",
    "open_observation_ids":"未关闭编号", "requires_human_inspection":"需人工检查",
    "planned_fraction":"计划进度", "verified_fraction":"实际进度", "variance":"进度偏差",
    "design_count":"设计数量", "matched_count":"匹配数量", "missing_design_ids":"缺失编号",
    "unexpected_installed_ids":"额外编号", "completion_ratio":"构件完成率",
    "by_ifc_type":"按构件类型", "evidence_type":"证据类型", "batch_id":"批次",
    "equivalent_exposure_hours":"等效暴露小时", "excursion_minutes":"估算超温分钟",
    "requires_human_review":"需人工复核", "model_status":"模型状态", "status":"复核状态",
    "error":"错误", "analysis":"分析", "verified_installed_count":"已核验数量",
    "review_required":"需复核", "no_threshold_excursion_detected":"未检测到超温",
    "insufficient_or_invalid_data":"数据不足或无效", "low":"低", "medium":"中",
    "high":"高", "critical":"严重",
}
CSS = """
:root{color-scheme:light;--navy:#142d43;--teal:#087f80;--border:#dbe5ec;--muted:#64788c}
*{box-sizing:border-box}body{margin:0;background:#eef3f7;color:#172e42;font:15px/1.55 system-ui,'Microsoft YaHei',sans-serif}
aside{position:fixed;inset:0 auto 0 0;width:228px;padding:30px 20px;background:var(--navy);color:#e9f1f5}
aside h2{font-size:21px;line-height:1.35;margin:0 0 24px}aside p{font-size:13px;color:#a9c0cf}aside a{display:block;margin:7px 0;padding:12px 15px;color:#e6f3f3;text-decoration:none;border-radius:7px}aside a:hover,aside a.active{background:#28536a;color:white}
.brand{color:#77d9d1;font-weight:700;letter-spacing:1px;font-size:13px}
main{margin-left:228px;padding:34px;max-width:1600px}header{display:flex;justify-content:space-between;align-items:center;gap:15px}h1{font-size:29px;margin:0 0 5px}h2{font-size:19px;margin:0 0 12px}h3{font-size:16px;margin:16px 0 8px}p{margin:5px 0 12px}.muted{color:var(--muted);font-size:13px}.version{color:var(--teal);border:1px solid #a3cccc;background:#effafa;padding:6px 12px;border-radius:20px;white-space:nowrap}
section{background:white;border:1px solid var(--border);border-radius:12px;margin:18px 0;padding:24px;box-shadow:0 3px 10px #14365208;overflow:auto}.controls{display:flex;align-items:center;flex-wrap:wrap;gap:9px;margin:10px 0}
button,.button{font:inherit;cursor:pointer;background:var(--teal);color:white;border:1px solid var(--teal);border-radius:7px;padding:9px 18px;text-decoration:none;display:inline-block;font-weight:600}.secondary{background:white;color:var(--teal)}.danger{background:white;color:#b33e46;border-color:#e0a5a5}select,input{font:inherit;padding:8px;border:1px solid #b8cbd8;border-radius:6px;background:white;color:#172e42}
textarea{display:block;width:100%;height:245px;resize:vertical;background:#f7fafc;border:1px solid #b9cbd9;border-radius:7px;padding:13px;font:14px/1.55 monospace;color:#13364d}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:12px 0}.metric{padding:15px;background:#f3fafb;border-left:4px solid #159797;border-radius:7px}.metric strong{display:block;font-size:24px;color:#065f64}.metric span{color:#526b7b;font-size:13px;overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;text-align:left;font-size:14px}th{background:#edf4f7;color:#334e62}td,th{padding:10px 12px;border-bottom:1px solid #dfe7ec;vertical-align:top;overflow-wrap:anywhere}td a{color:#076d79}.pill{display:inline-block;border-radius:20px;padding:3px 10px;background:#e4f4f4;color:#086e76;font-size:13px}
.alert{border:1px solid #f0c9a3;background:#fff3e6;color:#864009;border-radius:8px;padding:13px;margin:14px 0}.error{background:#fff0f0;color:#a02130;border-color:#eab3b8}.success{background:#e8f7ee;color:#1b6e43;border:1px solid #b4ddc6;padding:13px;border-radius:8px;margin:14px 0}
details{border:1px solid var(--border);padding:12px;border-radius:8px;margin:12px 0}summary{cursor:pointer;font-weight:600}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.6 monospace}.editor-row{display:flex;gap:8px;align-items:center;margin:6px 0}.editor-row label{min-width:140px;font-weight:600}.editor-row input{min-width:0;width:100%}.editor-table{margin:8px 0}.editor-table input{width:100%;min-width:75px}.editor-table button{padding:5px 9px}.editor-table th{font-size:13px}.editor-block{margin:12px 0;padding:12px;border:1px solid var(--border);border-radius:8px;overflow:auto}footer{color:#63798b;font-size:13px;margin-top:28px}
@media(max-width:780px){aside{position:static;width:auto;padding:15px}aside a{display:inline-block;padding:7px}aside h2{margin:0}main{margin:0;padding:15px}header{flex-wrap:wrap}}
"""
IMPORT_JS = """
const editor=document.getElementById('input');
const origin=document.getElementById('origin-label');
const file=document.getElementById('data-file');
const hidden=document.getElementById('source');
let sequence=0;
const visual=document.getElementById('visual-editor');
function changed(){sequence++;hidden.value='edited';origin.textContent='用户导入/编辑（来源待核验）'}
function node(tag,text){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e}
function inputFor(value,name,write){
 const e=node('input');e.setAttribute('aria-label',name);
 if(typeof value==='boolean'){e.type='checkbox';e.checked=value;e.style.width='auto';e.onchange=()=>write(e.checked)}
 else{e.type=typeof value==='number'?'number':'text';e.value=value??'';if(e.type==='number')e.step='any';e.oninput=()=>write(e.type==='number'?(e.value===''?'':Number(e.value)):e.value)}
 return e
}
function renderEditor(){
 if(!visual)return;
 visual.replaceChildren();
 let data;
 try{data=JSON.parse(editor.value);if(!data||typeof data!=='object'||Array.isArray(data))throw Error()}
 catch{visual.append(node('p','请先修正 JSON 数据。'));return}
 const sync=()=>{editor.value=JSON.stringify(data,null,2);changed()};
 function block(parent,value,key,assign){
  const box=node('div');box.className='editor-block';box.append(node('h3',key));parent.append(box);
  if(Array.isArray(value)){
   if(value.length&&value.every(v=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.values(v).every(x=>typeof x!=='object'))){
    const fields=[...new Set(value.flatMap(Object.keys))];const table=node('table');table.className='editor-table';
    const header=node('tr');fields.forEach(k=>header.append(node('th',k)));header.append(node('th','操作'));table.append(header);
    value.forEach((r,i)=>{const tr=node('tr');fields.forEach(k=>{const td=node('td');td.append(inputFor(r[k],key+' '+(i+1)+' '+k,v=>{r[k]=v;sync()}));tr.append(td)});
    const td=node('td');const b=node('button','移除');b.type='button';b.className='danger';b.onclick=()=>{value.splice(i,1);sync();renderEditor()};td.append(b);tr.append(td);table.append(tr)});
    box.append(table);const add=node('button','添加一条');add.type='button';add.className='secondary';
    add.onclick=()=>{const last=value.at(-1);value.push(Object.fromEntries(fields.map(k=>[k,typeof last[k]==='number'?0:typeof last[k]==='boolean'?false:''])));sync();renderEditor()};box.append(add)
   }else if(value.every(v=>typeof v!=='object')){
    value.forEach((v,i)=>{const row=node('div');row.className='editor-row';row.append(inputFor(v,key+' '+i,x=>{value[i]=x;sync()}));const b=node('button','移除');b.type='button';b.className='danger';b.onclick=()=>{value.splice(i,1);sync();renderEditor()};row.append(b);box.append(row)});
    const b=node('button','添加一条');b.type='button';b.className='secondary';b.onclick=()=>{value.push('');sync();renderEditor()};box.append(b)
   }else{
    value.forEach((v,i)=>{block(box,v,key+' '+(i+1),x=>{value[i]=x;sync()});const b=node('button','移除此项');b.type='button';b.className='danger';b.onclick=()=>{value.splice(i,1);sync();renderEditor()};box.append(b)});
    if(value.length){const b=node('button','复制最后一项');b.type='button';b.className='secondary';b.onclick=()=>{value.push(JSON.parse(JSON.stringify(value.at(-1))));sync();renderEditor()};box.append(b)}
   }
  }else if(value&&typeof value==='object'){
   Object.entries(value).forEach(([k,v])=>{if(v&&typeof v==='object'){block(box,v,k,x=>{value[k]=x;sync()})}else{const row=node('div');row.className='editor-row';row.append(node('label',k),inputFor(v,k,x=>{value[k]=x;sync()}));box.append(row)}});
  }else box.append(inputFor(value,key,assign));
 }
 Object.entries(data).forEach(([key,value])=>{if(value&&typeof value==='object'){block(visual,value,key,v=>{data[key]=v;sync()})}else{const row=node('div');row.className='editor-row';row.append(node('label',key),inputFor(value,key,x=>{data[key]=x;sync()}));visual.append(row)}});
}
const refresh=document.getElementById('refresh-editor');
if(refresh){refresh.onclick=renderEditor;renderEditor()}

if(editor){editor.addEventListener('input',()=>{changed();renderEditor()});}
if(file){file.addEventListener('change',async()=>{const f=file.files[0];if(!f)return;
const seq=++sequence;
try{if(f.size>2097152)throw new Error('文件超过 2 MB');
const raw=await f.text();if(seq!==sequence)return;
JSON.parse(raw);editor.value=raw;hidden.value='edited';origin.textContent='用户导入/编辑（来源待核验）';
renderEditor();document.getElementById('import-error').textContent='已导入 '+f.name;
}catch(e){document.getElementById('import-error').textContent='导入失败：'+e.message;} });}
"""

def escape(value):
    return html.escape(str(value), quote=True)


def serialize(value, *, pretty=False):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2 if pretty else None)


def load_json(raw):
    def pairs(items):
        result = {}
        for key, val in items:
            if key in result:
                raise ValueError("JSON 键重复：" + key)
            result[key] = val
        return result
    def constant(name):
        raise ValueError("不支持非有限值：" + name)
    data = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    if not isinstance(data, dict):
        raise ValueError("输入必须是 JSON 对象")
    return data


class Store:
    """SQLite persistence; a successful calculation and its input share one transaction."""
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS workbench_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT NOT NULL,
                mode TEXT NOT NULL, origin TEXT NOT NULL, input TEXT NOT NULL,
                result TEXT NOT NULL)""")

    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def add(self, mode, origin, data, result):
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO workbench_reports(created,mode,origin,input,result) VALUES(?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(timespec="seconds"), mode, origin,
                 serialize(data), serialize(result)),
            )
            return cursor.lastrowid

    def get(self, ident):
        with self.connect() as db:
            row = db.execute("SELECT * FROM workbench_reports WHERE id=?", (ident,)).fetchone()
        if row is None:
            raise KeyError("记录不存在")
        record = dict(row)
        record["input"] = json.loads(record["input"])
        record["result"] = json.loads(record["result"])
        return record

    def list(self, query=""):
        with self.connect() as db:
            rows = db.execute("""SELECT id,created,mode,origin FROM workbench_reports
                WHERE instr(mode, ?) > 0 OR instr(origin, ?) > 0 OR instr(CAST(id AS TEXT), ?) > 0
                ORDER BY id DESC LIMIT 200""", (query, query, query)).fetchall()
        return [dict(row) for row in rows]

    def delete(self, ident):
        with self.connect() as db:
            cursor = db.execute("DELETE FROM workbench_reports WHERE id=?", (ident,))
            if cursor.rowcount != 1:
                raise KeyError("记录不存在")


def display_value(value):
    if isinstance(value, bool):
        return "是" if value else "否"
    if isinstance(value, float):
        return format(value, ".4f").rstrip("0").rstrip(".") or "0"
    if isinstance(value, (list, dict)):
        return serialize(value)
    return LABELS.get(str(value), str(value))


def label(key):
    return LABELS.get(key, key)


def table(records):
    if not records:
        return '<p class="muted">无记录。</p>'
    keys = list(dict.fromkeys(k for row in records for k in row))
    head = "".join("<th>" + escape(label(k)) + "</th>" for k in keys)
    body = "".join("<tr>" + "".join("<td>" + escape(display_value(row.get(k, ""))) + "</td>" for k in keys) + "</tr>" for row in records)
    chart = ""
    for metric in ("drop_kpa","triage_score_kpa","similarity","variance_ratio","weighted_delay"):
        if metric in keys and records and all(isinstance(row.get(metric),(int,float)) for row in records):
            maximum=max(abs(row[metric]) for row in records) or 1
            cells=[]
            for row in records[:20]:
                value=row[metric]; name=row.get("sensor",row.get("pipe_id",row.get("candidate",row.get("package_id",""))))
                width=min(100,abs(value)/maximum*100)
                color="#ce774a" if value<0 else "#087f80"
                cells.append(f'<div style="display:flex;align-items:center;gap:9px;margin:5px 0"><span style="width:90px">{escape(name)}</span><div style="width:50%;background:#eaf1f4;height:13px"><div style="background:{color};width:{width:.2f}%;height:13px"></div></div><span>{escape(display_value(value))}</span></div>')
            chart=f'<h3>{escape(label(metric))} · 前20条</h3><div class="muted">条形长度表示绝对值，负值用橙色。</div>'+ "".join(cells)
            break
    return "<table><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table>" + chart


def results_view(result):
    parts = []
    if not isinstance(result, dict):
        return table(result) if isinstance(result, list) else escape(result)
    metrics = []
    for k, v in result.items():
        if isinstance(v, (int, float, bool)) and not isinstance(v, str):
            metrics.append(f'<div class="metric"><span>{escape(label(k))}</span><strong>{escape(display_value(v))}</strong></div>')
    if metrics:
        parts.append('<div class="grid">' + "".join(metrics) + '</div>')
    for k, v in result.items():
        if isinstance(v, (int, float, bool)):
            continue
        parts.append("<h3>" + escape(label(k)) + "</h3>")
        if isinstance(v, list) and all(isinstance(row, dict) for row in v):
            parts.append(table(v))
        elif isinstance(v, dict):
            parts.append(results_view(v))
        else:
            parts.append("<p>" + escape(display_value(v)) + "</p>")
    return "".join(parts)


def layout(content, active="work"):
    nav = [
        ("work", "/", "业务分析"),
        ("history", "/history", "历史记录"),
        ("guide", "/guide", "操作说明"),
    ]
    links = "".join(f'<a class="{"active" if key == active else ""}" href="{url}">{name}</a>' for key, url, name in nav)
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(TITLE)} V1.0</title><style>{CSS}</style></head>
<body><aside><div class="brand">本地业务工作台</div><h2>{escape(SHORT)}</h2>
{links}<p>数据保存在本机 SQLite 数据库。<br>无需联网 · 单用户模式</p></aside>
<main><header><div><h1>{escape(TITLE)}</h1><p class="muted">{escape(DESCRIPTION)}</p></div><span class="version">V1.0</span></header>
{content}<footer>© 软件运行记录仅供业务人员复核 · {escape(SHORT)} {VERSION}</footer></main>
<script>{IMPORT_JS}</script></body></html>"""


def workspace(mode, raw=None, origin=ORIGINS[0], message="", error=False):
    if mode not in MODES:
        mode = next(iter(MODES))
    config = MODES[mode]
    if raw is None:
        raw = serialize(get_sample(mode), pretty=True)
    buttons = "".join(f'<a class="button {"secondary" if m != mode else ""}" href="/?mode={m}">{escape(c["name"])}</a>' for m,c in MODES.items())
    feedback = f'<div class="alert {"error" if error else ""}" role="alert">{escape(message)}</div>' if message else ""
    return layout(f"""<section><h2>选择分析业务</h2><div class="controls">{buttons}</div>
<p>{escape(config["help"])}</p><div class="alert">{escape(config["warning"])}</div></section>
<section><h2>录入与导入</h2>{feedback}
<p class="muted">当前来源：<span id="origin-label">{escape(origin)}</span>。可直接编辑、添加或删除 JSON 记录。</p>
<div class="controls"><a class="button secondary" href="/?mode={mode}">载入模拟示例</a>
<a class="button secondary" href="/sample?mode={mode}">下载示例 JSON</a>
<label>导入 JSON <input id="data-file" type="file" accept=".json,application/json"></label></div>
<p id="import-error" class="muted" role="status"></p>
<form method="post" action="/analyze">
<input type="hidden" name="mode" value="{mode}"><input type="hidden" name="source" id="source" value="{"sample" if origin == ORIGINS[0] else "edited"}">
<div id="visual-editor"></div><details><summary>高级编辑 · 业务数据（JSON）</summary><label for="input">业务数据（JSON）</label><textarea name="input" id="input" required>{escape(raw)}</textarea><button type="button" class="secondary" id="refresh-editor">刷新表单</button></details>
<div class="controls"><button type="submit">执行分析并保存</button><a href="/history" class="button secondary">查看历史记录</a></div>
</form></section>""")


def detail(record, token, saved=False):
    ident = record["id"]
    feedback = '<div class="success" role="status">分析完成，输入和结果已保存到本机数据库。</div>' if saved else ""
    return layout(f"""<section>{feedback}<h2>分析报告 #{ident}</h2>
<p><span class="pill">{escape(MODES[record["mode"]]["name"])}</span> · {escape(record["origin"])} · {escape(record["created"])}</p>
<div class="alert">{escape(MODES[record["mode"]]["warning"])}</div>{results_view(record["result"])}
<div class="controls"><a class="button" href="/export?id={ident}">导出完整报告 JSON</a>
<a class="button secondary" href="/reuse?id={ident}">复用并编辑数据</a>
<a class="button secondary" href="/history">返回历史</a></div>
<details><summary>查看原始输入</summary><pre>{escape(serialize(record["input"],pretty=True))}</pre></details>
<details><summary>删除此报告</summary><form method="post" action="/delete"><input type="hidden" name="token" value="{escape(token)}"><input type="hidden" name="id" value="{ident}"><button class="danger">确认删除 #{ident}</button></form></details></section>""", "history")


def history_view(records, query):
    rows = "".join(f'<tr><td><a href="/report?id={r["id"]}">#{r["id"]}</a></td><td>{escape(MODES.get(r["mode"],{}).get("name",r["mode"]))}</td><td>{escape(r["origin"])}</td><td>{escape(r["created"])}</td><td><a href="/report?id={r["id"]}">查看</a> · <a href="/export?id={r["id"]}">导出</a></td></tr>' for r in records)
    return layout(f"""<section><h2>历史分析记录</h2><p class="muted">最近 200 条记录。点击编号查看完整报告；支持复用、导出和删除。</p>
<form method="get" action="/history" class="controls"><input name="q" value="{escape(query)}" placeholder="搜索编号、业务标识或来源"><button>搜索</button><a class="button secondary" href="/history">重置</a></form>
<table><thead><tr><th>编号</th><th>业务</th><th>来源</th><th>保存时间（UTC）</th><th>操作</th></tr></thead><tbody>{rows}</tbody></table>{'<p>暂无记录。</p>' if not rows else ''}</section>""", "history")


def guide_view():
    sections = "".join(f'<h3>{escape(c["name"])}</h3><p>{escape(c["help"])}</p><p class="muted">{escape(c["warning"])}</p>' for c in MODES.values())
    return layout(f"""<section><h2>操作说明</h2><ol><li>打开业务分析，选择分析类型。</li><li>载入示例，或导入符合示例结构的 JSON 文件。</li><li>编辑数据，点击执行分析并保存。</li><li>查看计算结果及复核说明，导出完整 JSON 报告。</li><li>进入历史记录，重新查询、复用或删除报告。关停后再次启动，历史记录保留。</li></ol>{sections}<p>备份时先停止软件，再复制 data/workbench.sqlite3。不要将服务暴露到公网。本地工作台不提供多用户认证。</p></section>""", "guide")


def make_handler(store, token):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LocalWorkbench/1.0"

        def respond(self, status, content, mime="text/html; charset=utf-8", filename=None):
            raw = content.encode("utf-8") if isinstance(content, str) else content
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(raw)

        def local_request(self):
            host = self.headers.get("Host", "").split(":")[0].lower()
            return host in ("localhost", "127.0.0.1")

        def redirect(self, path):
            self.send_response(303)
            self.send_header("Location", path)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):
            if not self.local_request():
                self.respond(403, "Local access only")
                return
            parsed = urlsplit(self.path)
            args = parse_qs(parsed.query)
            query = lambda key, default="": args.get(key, [default])[0]
            try:
                if parsed.path == "/health":
                    self.respond(200, serialize({"status":"ok","version":VERSION}), "application/json")
                elif parsed.path == "/":
                    self.respond(200, workspace(query("mode")))
                elif parsed.path == "/sample":
                    mode = query("mode")
                    self.respond(200, serialize(get_sample(mode),pretty=True), "application/json; charset=utf-8", f"{mode}-sample.json")
                elif parsed.path == "/history":
                    self.respond(200, history_view(store.list(query("q")),query("q")))
                elif parsed.path in ("/report", "/reuse", "/export"):
                    record = store.get(int(query("id")))
                    if parsed.path == "/report":
                        self.respond(200, detail(record,token,query("saved")=="1"))
                    elif parsed.path == "/reuse":
                        self.respond(200, workspace(record["mode"],serialize(record["input"],pretty=True),record["origin"]))
                    else:
                        self.respond(200, serialize(record,pretty=True), "application/json; charset=utf-8", f"report-{record['id']}.json")
                elif parsed.path == "/guide":
                    self.respond(200, guide_view())
                else:
                    self.respond(404, layout("<section>页面不存在。<a href='/'>返回</a></section>"))
            except (KeyError, ValueError):
                self.respond(404, layout("<section>记录或业务不存在。<a href='/history'>返回</a></section>"))

        def do_POST(self):
            if not self.local_request():
                self.respond(403, "Local access only")
                return
            # Reject cross-origin browser writes, including DNS rebinding.
            origin = self.headers.get("Origin")
            if origin and origin != "http://" + self.headers.get("Host", ""):
                self.respond(403, "Origin rejected")
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= MAX_INPUT * 3 + 4096:
                    raise ValueError("输入过大或为空")
                fields = parse_qs(self.rfile.read(size).decode("utf-8"), max_num_fields=8)
                get = lambda field, default="": fields.get(field, [default])[0]
                if self.path == "/analyze":
                    mode, raw = get("mode"), get("input")
                    source = ORIGINS[0] if get("source") == "sample" else ORIGINS[1]
                    try:
                        if len(raw.encode("utf-8")) > MAX_INPUT:
                            raise ValueError("输入超过 2 MB")
                        data = load_json(raw)
                        # Never label modified sample data as an unchanged simulated fixture.
                        if source == ORIGINS[0] and data != get_sample(mode):
                            source = ORIGINS[1]
                        result = calculate(mode,data)
                        serialize(result)
                        ident = store.add(mode,source,data,result)
                    except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError) as exc:
                        self.respond(400, workspace(mode,raw,source,"输入校验失败：" + str(exc),True))
                        return
                    self.redirect(f"/report?id={ident}&saved=1")
                elif self.path == "/delete":
                    if not secrets.compare_digest(get("token"),token):
                        self.respond(403,"Invalid token")
                        return
                    store.delete(int(get("id")))
                    self.redirect("/history")
                else:
                    self.respond(404,"Not found")
            except (ValueError, KeyError, UnicodeError):
                self.respond(400, layout("<section>请求无效。<a href='/'>返回</a></section>"))
    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", type=Path, default=Path("data/workbench.sqlite3"))
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    store = Store(args.db)
    server = ThreadingHTTPServer(("127.0.0.1",args.port),make_handler(store,secrets.token_urlsafe(32)))
    url = f"http://127.0.0.1:{server.server_port}"
    print(f"{TITLE} V1.0 · {url}",flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
