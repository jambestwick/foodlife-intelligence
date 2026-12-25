from foodlife.dashboard import SAMPLE,analyze,save_report,history

def test_demo_workflow(tmp_path):
    db=tmp_path/"reports.db"
    result=analyze(SAMPLE)
    assert isinstance(result,dict) and result
    save_report(db,SAMPLE,result)
    assert len(history(db))==1
