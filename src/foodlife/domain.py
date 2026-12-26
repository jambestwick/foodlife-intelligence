"""Cold-chain temperature-exposure review using explicitly configurable parameters."""
from datetime import datetime, timedelta, timezone
from math import isfinite
from .exposure import assess_temperature_history
from .batches import review_batches

TITLE = "智能食品质量与保质期管理系统"
SHORT = "冷链质量"
DESCRIPTION = "冷链温度记录 · 等效暴露核算 · 多批次复核"
WARNING = "仅用于温度暴露复核，不判定食品是否安全、是否新鲜或剩余保质期。"
MODES = {
    "temperature":{"name":"单批次暴露核算","help":"录入带时区的递增时间戳和温度、参考温度、Q10经验值及温度复核阈值。","warning":WARNING},
    "batches":{"name":"多批次冷链复核","help":"按批次输入独立温度序列；系统汇总超温和数据异常。","warning":WARNING},
}

def observations(values):
    t=datetime(2026,1,1,0,0,tzinfo=timezone.utc)
    return [{"timestamp":(t+timedelta(hours=i)).isoformat(),"temperature_c":v} for i,v in enumerate(values)]

def get_sample(mode):
    config={"reference_c":4,"q10":2,"allowed_max_c":6}
    if mode=="temperature":
        return {**config,"observations":observations([4,4,5,8,10,7,4,3])}
    if mode=="batches":
        return {**config,"batches":[{"batch_id":f"B{i:03}","observations":observations(v)}
                      for i,v in enumerate([[4,4,5,8,10,7,4,3],[3,4,5,5],[4,8,11,9,7,4],[4,4,4]],1)]}
    raise KeyError(mode)

def validate_config(data):
    ref,q10,max_c=(data[k] for k in ("reference_c","q10","allowed_max_c"))
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not isfinite(v) for v in (ref,q10,max_c)):
        raise ValueError("参考温度、阈值和 Q10 都须为有限数字")
    if not -100<=ref<=100 or not -100<=max_c<=100 or not 0.01<=q10<=10:
        raise ValueError("温度须在 -100 至 100 °C；Q10 在 0.01 至 10")
    return ref,q10,max_c

def validate_rows(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=10000:raise ValueError("温度记录数量无效")
    for row in rows:
        value=row["temperature_c"]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not isfinite(value) or not -100<=value<=100:
            raise ValueError("温度须为 -100 至 100 °C 的有限数字")

def calculate(mode,data):
    ref,q10,max_c=validate_config(data)
    if mode=="temperature":
        rows=data["observations"];validate_rows(rows)
        return assess_temperature_history(rows,ref,q10,max_c)
    if mode=="batches":
        batches=data["batches"]
        if not isinstance(batches,list) or not 1<=len(batches)<=1000:raise ValueError("批次数量无效")
        for batch in batches:validate_rows(batch["observations"])
        results=review_batches(batches,ref,q10,max_c)
        return {"批次数量":len(results),
                "超温复核批次":sum(r["status"]=="review_required" for r in results),
                "数据异常批次":sum(r["status"]=="insufficient_or_invalid_data" for r in results),
                "批次结果":results}
    raise KeyError(mode)
