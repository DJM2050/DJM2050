"""Availability, SLA and capacity calculations from declared records."""
import json, sys
from pathlib import Path

def analyze(data):
    out=[]
    for s in data.get("services",[]):
        window=s.get("window_minutes",0); down=s.get("downtime_minutes",0)
        if window<=0 or down<0 or down>window:
            out.append({"service_id":s.get("service_id"),"valid":False,"error":"invalid reporting window or downtime"}); continue
        availability=(window-down)/window*100
        target=s.get("availability_target_pct",0)
        resources={}
        for name,r in s.get("capacity",{}).items():
            cap=r.get("capacity",0); used=r.get("used",0)
            resources[name]={"headroom_pct":round((cap-used)/cap*100,2) if cap>0 and 0<=used<=cap else None,
                             "status":"OK" if cap>0 and 0<=used<=cap else "REVIEW"}
        out.append({"service_id":s.get("service_id"),"valid":True,"availability_pct":round(availability,4),
                    "sla_met":availability>=target,"target_pct":target,"capacity":resources})
    return {"service_count":len(out),"services":out}

def main(path):
    result=analyze(json.loads(Path(path).read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2))
    return 0 if all(x.get("valid") for x in result["services"]) else 1
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
