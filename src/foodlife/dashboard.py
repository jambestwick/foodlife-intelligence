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
    st.subheader("冷链温度记录")
    observations=st.data_editor(SAMPLE["observations"],num_rows="dynamic",key="temperatures")
    reference=st.number_input("参考温度 (°C)",value=4.0)
    q10=st.number_input("Q10 参数（经验值）",min_value=0.1,value=2.0)
    limit=st.number_input("温度复核阈值 (°C)",value=6.0)
    data={"observations":observations,"reference_c":reference,"q10":q10,"allowed_max_c":limit}
    if st.button("执行分析"):
        try:
            result=analyze(data)
            save_report(db_path,data,result)
            st.metric("等效暴露小时",round(result["equivalent_exposure_hours"],2))
            st.metric("超温分钟（估算）",round(result["excursion_minutes"],2))
            st.warning("仅供质量复核，不用于判定食品安全或延长保质期。")
            st.download_button("下载分析报告",json.dumps(result,ensure_ascii=False,indent=2),file_name="report.json",mime="application/json")
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            st.error(str(exc))
    st.subheader("最近分析记录")
    for ident,created,result in history(db_path):
        with st.expander(f"{ident} · {created}"):
            st.json(json.loads(result))

if __name__=="__main__": main()
