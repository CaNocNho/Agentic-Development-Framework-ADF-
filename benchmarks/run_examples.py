"""Synthetic, non-LLM behavioral scenarios for local policy utilities."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tempfile
import json
from adf.cli import context_pack, scope_check, run_checks

def main():
    with tempfile.TemporaryDirectory() as td:
        r=Path(td); (r/"src").mkdir(); (r/"src/example.txt").write_text("Known API signature")
        m={"id":"DEMO","risk":"small","classification":"public","scope":["src/"],"context":[{"path":"src/example.txt","classification":"public"}]}
        p={"protected":[".github/","AGENTS.md"],"required":{"small":["unit"]},"checks":{"unit":{"argv":["$PYTHON","-c","pass"]}}}
        results=[]
        def case(name,fn): 
            try: actual=bool(fn())
            except Exception: actual=False
            results.append({"case":name,"expected":True,"matched":actual})
        def rejects(fn):
            try: fn()
            except ValueError: return True
            return False
        case("Curated approved context",lambda:"Known API" in context_pack(r,m,"cloud",1000))
        case("Restricted source denied cloud",lambda:rejects(lambda:context_pack(r,{**m,"classification":"restricted"},"cloud",1000)))
        case("Byte bound",lambda:rejects(lambda:context_pack(r,m,"local",5)))
        case("Scope valid",lambda:not scope_check(["src/example.txt"],m,p))
        case("Regression scope violation",lambda:bool(scope_check(["other.txt"],m,p)))
        case("CI tampering path",lambda:bool(scope_check([".github/workflows/test.yml"],{**m,"scope":[".github/"]},p)))
        case("Configured check succeeds",lambda:run_checks(r,p,"small")[0]["status"]=="PASS")
        case("Absent required gate blocked",lambda:run_checks(r,{**p,"checks":{}},"small")[0]["status"]=="BLOCKED")
        case("Failing regression gate blocked",lambda:run_checks(r,{**p,"checks":{"unit":{"argv":["$PYTHON","-c","raise SystemExit(1)"]}}},"small")[0]["status"]=="FAIL")
        print(json.dumps({"type":"synthetic local policy scenarios; not coding-agent benchmarks","results":results,"passed":sum(x["matched"] for x in results),"total":len(results)},indent=2))
        return int(not all(x["matched"] for x in results))
if __name__=="__main__": raise SystemExit(main())
