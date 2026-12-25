"""Local demonstration dashboard with persistent analysis history."""
import json
import sqlite3
from pathlib import Path

TITLE="智能食品质量与保质期管理系统"
SAMPLE=json.loads("{\"reference_c\":4,\"observations\":[{\"timestamp\":\"2026-01-01T00:00:00Z\",\"temperature_c\":4},{\"timestamp\":\"2026-01-01T01:00:00Z\",\"temperature_c\":8}]}")

def analyze(data):
    from foodlife import assess_temperature_history
    return assess_temperature_history(data["observations"],data["reference_c"],data.get("q10",2),data.get("allowed_max_c"))

def save_report(db_path, data, result):
    with sqlite3.connect(db_path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, input TEXT NOT NULL, result TEXT NOT NULL)")
        db.execute("INSERT INTO reports(input,result) VALUES (?,?)",(json.dumps(data,ensure_ascii=False),json.dumps(result,ensure_ascii=False)))

def history(db_path):
    with sqlite3.connect(db_path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, input TEXT NOT NULL, result TEXT NOT NULL)")
        return db.execute("SELECT id,created,result FROM reports ORDER BY id DESC LIMIT 50").fetchall()

def main():
    import streamlit as st
    st.set_page_config(page_title=TITLE,layout="wide")
    st.title(TITLE)
    st.caption("本地演示 · 示例为合成数据 · 结果须经专业人员复核")
    db_path=Path("reports.sqlite3")
    raw=st.text_area("业务输入（JSON）",json.dumps(SAMPLE,ensure_ascii=False,indent=2),height=300)
    if st.button("执行分析"):
        try:
            data=json.loads(raw)
            result=analyze(data)
            save_report(db_path,data,result)
            st.json(result)
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            st.error(str(exc))
    st.subheader("最近分析记录")
    for ident,created,result in history(db_path):
        with st.expander(f"{ident} · {created}"):
            st.json(json.loads(result))

if __name__=="__main__": main()
