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
    with st.sidebar:
        st.header("业务工作台")
        st.caption("V1.0 候选版")
        st.write("数据录入 · 专业分析 · 历史记录")
        st.caption("本地 SQLite 存储")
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
            st.session_state["latest_report"]=result
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            st.error(str(exc))
    with st.expander("多批次冷链复核"):
        from foodlife.batches import review_batches
        batch_rows=st.data_editor([{"batch_id":"B1",**r} for r in SAMPLE["observations"]],num_rows="dynamic",key="batch_rows")
        if st.button("复核全部批次"):
            try:
                grouped={}
                for r in batch_rows:
                    grouped.setdefault(r["batch_id"],[]).append({"timestamp":r["timestamp"],"temperature_c":r["temperature_c"]})
                result=review_batches([{"batch_id":k,"observations":v} for k,v in grouped.items()],reference,q10,limit)
                save_report(db_path,{"batches":grouped,"reference_c":reference,"q10":q10,"allowed_max_c":limit},result)
                st.json(result)
            except (ValueError,TypeError,KeyError) as exc:
                st.error(str(exc))
    with st.expander("食品巡检照片质量检查"):
        from foodlife.vision import inspect_image_quality
        from tempfile import TemporaryDirectory
        uploaded=st.file_uploader("巡检照片",type=["png","jpg","jpeg"])
        if st.button("检查照片质量") and uploaded is not None:
            try:
                with TemporaryDirectory() as directory:
                    path=Path(directory)/"inspection.image"
                    path.write_bytes(uploaded.getvalue())
                    result=inspect_image_quality(path)
                st.image(uploaded.getvalue())
                st.json(result)
                st.caption("仅检查照片质量，不判断食品新鲜度或安全性。")
            except Exception as exc:
                st.error(f"图像检查失败：{exc}")
    if "latest_report" in st.session_state:
        st.download_button("下载最近基础分析报告",json.dumps(st.session_state["latest_report"],ensure_ascii=False,indent=2),file_name="report.json",mime="application/json")
    st.subheader("最近分析记录")
    for ident,created,result in history(db_path):
        with st.expander(f"{ident} · {created}"):
            st.json(json.loads(result))

if __name__=="__main__": main()
