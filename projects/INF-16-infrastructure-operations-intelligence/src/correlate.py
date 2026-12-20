"""Deterministic grouping of synthetic operations events."""
import json,sys
from pathlib import Path

SEVERITY={"info":1,"warning":2,"critical":3}
def correlate(data):
 groups={}
 window=data.get("window_minutes",15)
 for event in data.get("events",[]):
  key=(event.get("service_id"),event.get("correlation_key"))
  groups.setdefault(key,[]).append(event)
 results=[]
 for (service,key),events in groups.items():
  severities=[SEVERITY.get(e.get("severity"),0) for e in events]
  unknown=[e.get("id") for e in events if e.get("severity") not in SEVERITY]
  results.append({"service_id":service,"correlation_key":key,"event_ids":[e.get("id") for e in events],
                  "event_count":len(events),"max_severity":max(severities,default=0),
                  "severity_label":next((k for k,v in SEVERITY.items() if v==max(severities,default=0)),"unknown"),
                  "unknown_severity_event_ids":unknown,"window_minutes":window})
 return {"group_count":len(results),"groups":results}
def main(path):
 r=correlate(json.loads(Path(path).read_text(encoding="utf-8"))); print(json.dumps(r,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
