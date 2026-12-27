import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from adf.cli import context_pack, scope_check, run_checks, safe_path, changes, verify

class ADFTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        (self.root/"src").mkdir()
        (self.root/"src/a.txt").write_text("business rule",encoding="utf-8")
        self.m={"id":"CR-1","risk":"small","classification":"public","scope":["src/"],
                "context":[{"path":"src/a.txt","classification":"public"}]}
        self.p={"protected":[".github/","AGENTS.md"],"required":{"small":["unit"]},
                "checks":{"unit":{"argv":["$PYTHON","-c","print('passed')"]}}}
    def test_context_valid(self):
        self.assertIn("business rule",context_pack(self.root,self.m,"cloud",1000))
    def test_context_restricted_cloud(self):
        self.m["classification"]="restricted"
        with self.assertRaises(ValueError): context_pack(self.root,self.m,"cloud",1000)
    def test_context_restricted_local(self):
        self.m["classification"]="restricted"
        self.assertIn("business rule",context_pack(self.root,self.m,"local",1000))
    def test_context_entry_route(self):
        self.m["context"][0]["classification"]="internal"
        with self.assertRaises(ValueError): context_pack(self.root,self.m,"cloud",1000)
    def test_context_invalid_class(self):
        self.m["classification"]="unknown"
        with self.assertRaises(ValueError): context_pack(self.root,self.m,"local",1000)
    def test_context_budget(self):
        with self.assertRaises(ValueError): context_pack(self.root,self.m,"local",10)
    def test_no_traversal(self):
        with self.assertRaises(ValueError): safe_path(self.root,"../file")
    def test_no_absolute(self):
        with self.assertRaises(ValueError): safe_path(self.root,str(self.root/"src/a.txt"))
    def test_no_secrets(self):
        (self.root/".env").write_text("key=fake")
        with self.assertRaises(ValueError): safe_path(self.root,".env")
    def test_no_duplicate(self):
        self.m["context"]*=2
        with self.assertRaises(ValueError): context_pack(self.root,self.m,"local",1000)
    def test_scope_allowed(self):
        self.assertEqual([],scope_check(["src/a.txt"],self.m,self.p))
    def test_scope_outside(self):
        self.assertIn("Outside",scope_check(["readme.md"],self.m,self.p)[0])
    def test_protected(self):
        self.m["scope"].append(".github/")
        self.assertIn("Protected",scope_check([".github/workflow.yml"],self.m,self.p)[0])
    def test_case_insensitive_protected(self):
        self.m["scope"].append(".GITHUB/")
        self.assertIn("Protected",scope_check([".GITHUB/workflow.yml"],self.m,self.p)[0])
    def test_gate_pass(self):
        self.assertEqual("PASS",run_checks(self.root,self.p,"small")[0]["status"])
    def test_gate_failed(self):
        self.p["checks"]["unit"]["argv"]=["$PYTHON","-c","raise SystemExit(1)"]
        self.assertEqual("FAIL",run_checks(self.root,self.p,"small")[0]["status"])
    def test_gate_missing(self):
        self.p["checks"]={}
        self.assertEqual("BLOCKED",run_checks(self.root,self.p,"small")[0]["status"])
    def test_gate_no_config(self):
        self.p["required"]["small"]=[]
        self.assertEqual("BLOCKED",run_checks(self.root,self.p,"small")[0]["status"])
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),*args],stderr=subprocess.STDOUT).decode().strip()
    def setup_git(self):
        self.git("init")
        self.git("add",".")
        self.git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","base")
        self.m["base"]=self.git("rev-parse","HEAD")
    def test_git_untracked_and_modified(self):
        self.setup_git()
        (self.root/"src/a.txt").write_text("changed")
        (self.root/"src/new.txt").write_text("new")
        self.assertEqual(["src/a.txt","src/new.txt"],changes(self.root,self.m["base"]))
    def test_report_never_releases(self):
        self.setup_git()
        (self.root/"src/a.txt").write_text("changed")
        result=verify(self.root,self.m,self.p)
        self.assertEqual("PASS",result["local_gate"])
        self.assertIs(False,result["release_authorized"])
    def test_report_scope_blocks(self):
        self.setup_git()
        (self.root/"rogue.txt").write_text("out of scope")
        result=verify(self.root,self.m,self.p)
        self.assertEqual("BLOCKED",result["local_gate"])
        self.assertFalse(result["checks"])
    def test_report_mutation_blocks(self):
        self.setup_git()
        self.p["checks"]["unit"]["argv"]=["$PYTHON","-c","from pathlib import Path; Path('src/a.txt').write_text('changed')"]
        self.assertEqual("BLOCKED",verify(self.root,self.m,self.p)["local_gate"])

if __name__=="__main__":
    unittest.main()
