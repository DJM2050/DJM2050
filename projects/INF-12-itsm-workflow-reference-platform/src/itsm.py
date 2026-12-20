"""Minimal governed ticket lifecycle state machine."""
import json, sys
from pathlib import Path

TRANSITIONS={"New":{"Assigned","Rejected"},"Assigned":{"In Progress","Rejected"},
             "In Progress":{"Resolved","Assigned"},"Resolved":{"Closed","In Progress"},
             "Closed":set(),"Rejected":set()}
ROLES={"agent":{"Assigned","In Progress","Resolved"},"manager":{"Assigned","Rejected","Closed"},
       "requester":{"Closed"}}

def process(ticket):
    errors=[]; events=[]; state=ticket.get("state","New")
    if not ticket.get("id"): errors.append("ticket id is required")
    if not ticket.get("summary"): errors.append("summary is required")
    if ticket.get("priority") not in {"P1","P2","P3","P4"}: errors.append("priority must be P1, P2, P3 or P4")
    if errors: return {"accepted":False,"errors":errors,"events":[],"final_state":state}
    events.append({"event":"created","state":state})
    for step in ticket.get("transitions",[]):
        target,role=step.get("to"),step.get("role")
        if target not in TRANSITIONS.get(state,set()):
            errors.append(f"transition {state} -> {target} is not allowed"); break
        if target not in ROLES.get(role,set()):
            errors.append(f"role {role} cannot transition to {target}"); break
        state=target
        events.append({"event":"state_changed","state":state,"actor_role":role})
    return {"accepted":not errors,"errors":errors,"events":events,"final_state":state,
            "sla_targets_hours":ticket.get("sla_targets_hours",{})}

def main(path):
    result=process(json.loads(Path(path).read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2)); return 0 if result["accepted"] else 1

if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
