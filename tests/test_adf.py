import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch
from adf.cli import context_pack, scope_check, run_checks, safe_path, changes, verify
from adf.start import start, search, record_error
from adf.runner import command
from adf.install import install_skills
from adf.graph import graph_build
from adf.discovery import skill_catalog, skill_read, find_files, find_text, excerpt
from adf.vault import sync_vault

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
    def test_bounded_discovery_and_skill_lookup(self):
        source=Path(__file__).resolve().parents[1]
        self.assertTrue(any(row["name"]=="adf-context" for row in skill_catalog(source,"context")))
        self.assertIn("name: adf-context",skill_read(source,"adf-context"))
        self.assertIn("name: adf-context",skill_read(source,"adf-context",200,1,3))
        with self.assertRaises(ValueError): skill_read(source,"../other")
        self.assertEqual(["src/a.txt"],find_files(self.root,"a.txt"))
        self.assertEqual(1,find_text(self.root,"business",1)[0]["line"])
        self.assertEqual(["business rule"],excerpt(self.root,"src/a.txt",1,1)["lines"])
        with self.assertRaises(ValueError): excerpt(self.root,"../outside")
    def test_shared_vault_preserves_handwritten_and_edited_notes(self):
        generated=self.root/"generated"
        generated.mkdir()
        (generated/"graph.canvas").write_text("v1",encoding="utf-8")
        vault=self.root/"vault"
        vault.mkdir()
        first=sync_vault(self.root,generated,vault)
        location=Path(first["vault"])
        (location.parent/"My note.md").write_text("handwritten",encoding="utf-8")
        (generated/"graph.canvas").write_text("v2",encoding="utf-8")
        sync_vault(self.root,generated,vault)
        self.assertEqual("handwritten",(location.parent/"My note.md").read_text())
        (location/"graph.canvas").write_text("my edit",encoding="utf-8")
        with self.assertRaises(ValueError): sync_vault(self.root,generated,vault)
        self.assertEqual("my edit",(location/"graph.canvas").read_text())
    def test_start_creates_restricted_memory(self):
        path=start(self.root,"Build an app","TASK-1")
        task=json.loads(path.read_text(encoding="utf-8"))
        index=json.loads((self.root/".adf/index.json").read_text(encoding="utf-8"))
        self.assertEqual("restricted",task["classification"])
        self.assertEqual("intake",task["status"])
        self.assertEqual(["TASK-1"],index["tasks"])
    def test_start_rejects_duplicate_and_invalid_id(self):
        start(self.root,"First","TASK-1")
        with self.assertRaises(ValueError): start(self.root,"Again","TASK-1")
        with self.assertRaises(ValueError): start(self.root,"Bad","../escape")
    def test_memory_search_returns_bounded_metadata(self):
        start(self.root,"Build a shop MVP","SHOP-1")
        self.assertEqual(["SHOP-1"],[x["id"] for x in search(self.root,"shop")])
        self.assertEqual([],search(self.root,"secret"))
        with self.assertRaises(ValueError): search(self.root,"shop",0)
    def test_start_rejects_symlinked_memory(self):
        outside=Path(self.tmp.name).parent / (self.root.name + "-outside")
        try:
            (self.root/".adf").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError): start(self.root,"Build","TASK-1")
    def test_error_memory_stays_observed(self):
        path=record_error(self.root,"ERR-1","Agent invented an API","test_api.py failed")
        record=json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual("observed",record["status"])
        self.assertIsNone(record["verified_fix"])
        with self.assertRaises(ValueError): record_error(self.root,"ERR-1","again","evidence")
        with self.assertRaises(ValueError): record_error(self.root,"../escape","bad","evidence")
    def test_runner_requires_explicit_public_cloud_route(self):
        fake=lambda name: name + ".exe"
        with self.assertRaises(ValueError): command(self.root,"TASK-1","restricted","cloud",which=fake)
        with self.assertRaises(ValueError): command(self.root,"TASK-1","public",None,which=fake)
        args=command(self.root,"TASK-1","public","cloud",which=fake)
        self.assertEqual("codex.exe",args[0])
        self.assertIn(".adf/tasks/TASK-1.json",args[-1])
    def test_runner_local_requires_explicit_provider(self):
        fake=lambda name: name + ".exe"
        with self.assertRaises(ValueError): command(self.root,"TASK-1","restricted","local",which=fake)
        args=command(self.root,"TASK-1","restricted","local",local_provider="ollama",which=fake)
        self.assertIn("--oss",args)
    def test_runner_detects_claude_when_codex_missing(self):
        fake=lambda name: "claude.exe" if name == "claude" else None
        args=command(self.root,"TASK-1","public","cloud",which=fake)
        self.assertEqual(["claude.exe","--permission-mode","default"],args[:3])
    def test_start_can_classify_public(self):
        task=json.loads(start(self.root,"Public demo","PUBLIC-1","public").read_text(encoding="utf-8"))
        self.assertEqual("public",task["classification"])
    def test_install_skills_dry_run_and_preserve_existing(self):
        source=self.root/"framework"
        target=self.root/"target"
        (source/"skills/adf-start").mkdir(parents=True)
        (source/"skills/adf-start/SKILL.md").write_text("---\nname: adf-start\n---\n",encoding="utf-8")
        target.mkdir()
        preview=install_skills(source,target,dry_run=True)
        self.assertEqual("would_copy",preview[0]["status"])
        self.assertFalse((target/".agents").exists())
        installed=install_skills(source,target)
        self.assertEqual("copied",installed[0]["status"])
        self.assertEqual("preserved",install_skills(source,target)[0]["status"])
        self.assertTrue((target/".agents/skills/adf-start/SKILL.md").is_file())
    def test_install_skills_rejects_unknown_external(self):
        source=self.root/"framework"
        target=self.root/"target"
        (source/"skills/adf-start").mkdir(parents=True)
        (source/"skills/adf-start/SKILL.md").write_text("skill",encoding="utf-8")
        target.mkdir()
        with self.assertRaises(ValueError): install_skills(source,target,external_skills=("../escape",))
    def test_install_creates_codex_defaults_and_working_cmd_launcher(self):
        source=Path(__file__).resolve().parents[1]
        target=self.root/"target"
        target.mkdir()
        preview=install_skills(source,target,dry_run=True)
        self.assertEqual("would_create",next(a for a in preview if a["skill"]=="codex-defaults")["status"])
        self.assertFalse((target/"AGENTS.md").exists())
        install_skills(source,target)
        self.assertIn("README.md",(target/"AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue((target/"adf.cmd").is_file())
        if sys.platform == "win32":
            done=subprocess.run(["cmd","/c","adf.cmd","--help"],cwd=target,
                                capture_output=True,text=True)
            self.assertEqual(0,done.returncode,done.stderr)
            self.assertIn("install-skills",done.stdout)
            created=subprocess.run(["cmd","/c","adf.cmd","start","--root",".",
                                    "--id","UI-1","--request","Review repo"],cwd=target,
                                   capture_output=True,text=True)
            self.assertEqual(0,created.returncode,created.stderr)
            self.assertTrue((target/".adf/tasks/UI-1.json").is_file())
    def test_install_preserves_existing_agents_md_and_proposes_merge(self):
        source=Path(__file__).resolve().parents[1]
        target=self.root/"target"
        target.mkdir()
        (target/"AGENTS.md").write_text("Existing project rules\n",encoding="utf-8")
        actions=install_skills(source,target)
        proposal=next(a for a in actions if a["skill"]=="codex-defaults")
        self.assertEqual("needs_review",proposal["status"])
        self.assertIn("README.md",proposal["proposal"])
        self.assertEqual("Existing project rules\n",(target/"AGENTS.md").read_text(encoding="utf-8"))
    def test_install_updates_named_adf_skill_with_backup(self):
        source=self.root/"framework"
        target=self.root/"target"
        (source/"skills/adf-start").mkdir(parents=True)
        (source/"skills/adf-start/SKILL.md").write_text("new",encoding="utf-8")
        (target/".agents/skills/adf-start").mkdir(parents=True)
        (target/".agents/skills/adf-start/SKILL.md").write_text("user edit",encoding="utf-8")
        preview=install_skills(source,target,dry_run=True,update_adf_skills=("adf-start",))
        self.assertEqual("would_update_with_backup",preview[0]["status"])
        self.assertEqual("user edit",(target/".agents/skills/adf-start/SKILL.md").read_text())
        actions=install_skills(source,target,update_adf_skills=("adf-start",))
        self.assertEqual("updated",actions[0]["status"])
        self.assertEqual("new",(target/".agents/skills/adf-start/SKILL.md").read_text())
        self.assertEqual("user edit",(Path(actions[0]["backup"])/"SKILL.md").read_text())
        (target/".agents/skills/adf-start/SKILL.md").write_text("my local change",encoding="utf-8")
        protected=install_skills(source,target,update_adf_skills=("adf-start",))
        self.assertEqual("modified_preserved",protected[0]["status"])
        self.assertEqual("my local change",(target/".agents/skills/adf-start/SKILL.md").read_text())
    def test_graph_build_forces_local_code_only_and_exports_vault(self):
        binary=self.root/"graphify.exe"
        binary.write_bytes(b"test")
        calls=[]
        def run(argv,**kwargs):
            calls.append((argv,kwargs))
            self.assertEqual("none",kwargs["env"]["GRAPHIFY_BACKEND"])
            if argv[1]=="extract":
                self.assertEqual(["extract",".","--code-only"],argv[1:])
                graph=self.root/".adf/graphify-out/graph.json"
                graph.parent.mkdir(parents=True)
                graph.write_text("{}")
            else:
                canvas=self.root/".adf/architecture-vault/graph.canvas"
                canvas.parent.mkdir(parents=True)
                canvas.write_text("{}")
            return SimpleNamespace(returncode=0,stderr="")
        with patch("adf.graph.subprocess.run",side_effect=run):
            vault=self.root/"vault"
            vault.mkdir()
            result=graph_build(self.root,str(binary),obsidian=True,vault_root=vault)
        self.assertEqual(2,len(calls))
        self.assertTrue(Path(result["graph"]).is_file())
        self.assertTrue((Path(result["vault"])/"graph.canvas").is_file())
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
