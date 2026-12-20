"""Evidence-oriented governance checks for infrastructure proposals."""
import json,sys
from pathlib import Path

REQUIRED_REVIEWS={"business_owner","architecture","security","operations"}
def assess(data):
 results=[]
 for p in data.get("proposals",[]):
  issues=[]
  for key in ("id","name","owner","classification","currency"):
   if not p.get(key): issues.append(f"missing {key}")
  if p.get("classification") not in {"CAPEX","OPEX"}: issues.append("classification must be CAPEX or OPEX")
  amount=p.get("amount")
  if not isinstance(amount,(int,float)) or amount<0: issues.append("amount must be a non-negative number")
  reviews=p.get("reviews",{})
  for review in REQUIRED_REVIEWS:
   if reviews.get(review)!="approved": issues.append(f"{review} review not approved")
  if p.get("lifecycle_risk") not in {"low","medium","high","critical"}: issues.append("invalid lifecycle risk")
  if p.get("approval_status")!="approved": issues.append("investment approval not recorded")
  results.append({"proposal_id":p.get("id"),"decision":"READY" if not issues else "HOLD","issues":issues})
 return {"proposal_count":len(results),"ready_count":sum(x["decision"]=="READY" for x in results),"results":results}
def main(path):
 r=assess(json.loads(Path(path).read_text(encoding="utf-8"))); print(json.dumps(r,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
