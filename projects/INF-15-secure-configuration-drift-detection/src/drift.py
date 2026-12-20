"""Compare observed declared settings with a required baseline."""
import json,sys
from pathlib import Path

def assess(data):
 baseline=data.get("baseline",{}); observed=data.get("observed",{})
 findings=[]
 for key,expected in baseline.items():
  if key not in observed: findings.append({"setting":key,"status":"MISSING","expected":expected})
  elif observed[key]!=expected: findings.append({"setting":key,"status":"DRIFT","expected":expected,"observed":observed[key]})
 for key,value in observed.items():
  if key not in baseline: findings.append({"setting":key,"status":"UNBASELINED","observed":value})
 return {"compliant":not findings,"baseline_count":len(baseline),"observed_count":len(observed),"findings":findings}
def main(path):
 r=assess(json.loads(Path(path).read_text(encoding="utf-8"))); print(json.dumps(r,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
