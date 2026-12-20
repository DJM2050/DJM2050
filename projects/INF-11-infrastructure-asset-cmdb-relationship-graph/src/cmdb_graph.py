"""Integrity and dependency checks for a small CMDB graph."""
import json, sys
from pathlib import Path

def validate(data):
    errors=[]; items=data.get("items",[]); edges=data.get("dependencies",[])
    ids=[x.get("id") for x in items]
    if len(ids)!=len(set(ids)): errors.append("CI IDs must be unique")
    known=set(ids)
    for item in items:
        for field in ("id","name","type","owner"):
            if not item.get(field): errors.append(f"CI missing {field}")
    graph={i:[] for i in known}
    for edge in edges:
        src,dst=edge.get("from"),edge.get("to")
        if src not in known or dst not in known:
            errors.append("dependency contains unknown CI reference")
        elif src==dst: errors.append("self-dependency is not allowed")
        else: graph[src].append(dst)
    visiting=set(); visited=set(); cycle=False
    def visit(node):
        nonlocal cycle
        if node in visiting: cycle=True; return
        if node in visited: return
        visiting.add(node)
        for nxt in graph[node]: visit(nxt)
        visiting.remove(node); visited.add(node)
    for node in graph: visit(node)
    if cycle: errors.append("dependency cycle detected")
    services=[x["id"] for x in items if x.get("type")=="service"]
    without_dependencies=[s for s in services if not graph.get(s)]
    return {"valid":not errors,"ci_count":len(items),"dependency_count":len(edges),
            "service_ids_without_dependencies":without_dependencies,"errors":errors}

def main(path):
    result=validate(json.loads(Path(path).read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2)); return 0 if result["valid"] else 1

if __name__=="__main__": raise SystemExit(main(sys.argv[1]))
