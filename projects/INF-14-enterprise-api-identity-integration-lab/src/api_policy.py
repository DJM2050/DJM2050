"""Validate API metadata and evaluate declared scope grants."""
import json,sys
from pathlib import Path
METHODS={"GET","POST","PUT","PATCH","DELETE"}
AUTH={"none","oauth2"}

def validate(data):
 errors=[]; ops=data.get("operations",[]); ids=[o.get("id") for o in ops]
 if len(ids)!=len(set(ids)): errors.append("operation IDs must be unique")
 for o in ops:
  if not all(o.get(k) for k in ("id","path","method")): errors.append("operation missing required metadata")
  if o.get("method") not in METHODS: errors.append(f"{o.get('id')}: unsupported HTTP method")
  if o.get("auth") not in AUTH: errors.append(f"{o.get('id')}: unsupported auth mode")
  if o.get("auth")=="oauth2" and not o.get("required_scopes"): errors.append(f"{o.get('id')}: OAuth2 operation requires scopes")
 decisions=[]
 for request in data.get("requests",[]):
  op=next((x for x in ops if x.get("id")==request.get("operation_id")),None)
  if not op: decisions.append({"caller":request.get("caller"),"allowed":False,"reason":"unknown operation"}); continue
  if op.get("auth")=="none": allowed=True
  else: allowed=set(op.get("required_scopes",[])).issubset(set(request.get("granted_scopes",[])))
  decisions.append({"caller":request.get("caller"),"operation_id":op["id"],"allowed":allowed,
                    "reason":"scope policy satisfied" if allowed else "required scopes missing"})
 return {"valid":not errors,"errors":errors,"decisions":decisions}
def main(path):
 r=validate(json.loads(Path(path).read_text(encoding="utf-8"))); print(json.dumps(r,indent=2)); return 0 if r["valid"] else 1
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
