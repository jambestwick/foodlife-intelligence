"""JSON command-line interface for FoodLife exposure review."""
import argparse,json,sys
from .exposure import assess_temperature_history

def main(argv=None):
    parser=argparse.ArgumentParser(description="Food storage temperature exposure review")
    parser.add_argument("input",help="JSON file containing observations and model assumptions")
    args=parser.parse_args(argv)
    try:
        with open(args.input,encoding="utf-8") as f: data=json.load(f)
        result=assess_temperature_history(data["observations"],data["reference_c"],data.get("q10",2.0),data.get("allowed_max_c"))
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(f"input error: {exc}",file=sys.stderr); return 2
if __name__=="__main__": raise SystemExit(main())
