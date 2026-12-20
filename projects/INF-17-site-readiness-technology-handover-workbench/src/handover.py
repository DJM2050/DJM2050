"""Site readiness gate and BOQ-to-installed asset reconciliation."""
import json,sys
from pathlib import Path

def assess(data):
 errors=[]; gates=data.get("readiness_gates",[])
 for g in gates:
  if not g.get("name"): errors.append("readiness gate missing name")
  if g.get("status") not in {"passed","waived","pending","failed"}: errors.append("invalid readiness gate status")
  if g.get("status")=="waived" and not g.get("waiver_reference"): errors.append("waived gate requires waiver reference")
 blockers=[g.get("name") for g in gates if g.get("status") in {"pending","failed"}]
 boq=data.get("boq",[]); installed=data.get("installed_assets",[])
 b_ids=[x.get("id") for x in boq]; i_ids=[x.get("id") for x in installed]
 if len(b_ids)!=len(set(b_ids)): errors.append("BOQ IDs must be unique")
 if len(i_ids)!=len(set(i_ids)): errors.append("installed asset IDs must be unique")
 actual={x.get("boq_id"):x for x in installed}
 variances=[]
 for item in boq:
  found=actual.get(item.get("id"))
  if not found: variances.append({"boq_id":item.get("id"),"status":"NOT_INSTALLED"}); continue
  planned=item.get("quantity",0); qty=found.get("quantity",0)
  if planned!=qty: variances.append({"boq_id":item.get("id"),"status":"QUANTITY_VARIANCE","planned":planned,"installed":qty})
 planned_ids=set(b_ids)
 unmatched=[x.get("id") for x in installed if x.get("boq_id") not in planned_ids]
 return {"valid":not errors,"readiness_passed":not blockers and not errors,"blockers":blockers,
         "variances":variances,"unmatched_installed_assets":unmatched,"errors":errors}
def main(path):
 r=assess(json.loads(Path(path).read_text(encoding="utf-8"))); print(json.dumps(r,indent=2)); return 0 if r["valid"] else 1
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
