#!/usr/bin/env python3
"""Behavior tests for OpenCode 2.x agent permissions against the real CLI.

Run with --opencode /path/to/opencode. Static permission-matrix coverage lives in
scripts/check-opencode-adapter.sh; this file exercises the live tool registry.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
OPENCODE_GENERATOR = REPO_ROOT / "scripts/sync-opencode.py"
OPENCODE_BASELINE = REPO_ROOT / "skills/story-setup/references/opencode"


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )


def write_raw_agent(directory: Path, name: str, capability_lines: str) -> None:
    text = (
        "---\n"
        f"name: {name}\n"
        f"description: {name} fixture\n"
        f"{capability_lines.rstrip()}\n"
        "maxTurns: 3\n"
        "---\n"
        f"# {name}\n\nCapability fixture.\n"
    )
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{name}.md").write_text(text, encoding="utf-8")


def run_opencode_fixture(root: Path, source_agents: Path) -> subprocess.CompletedProcess[str]:
    scripts = root / "scripts"
    scripts.mkdir(parents=True)
    shutil.copy2(OPENCODE_GENERATOR, scripts / OPENCODE_GENERATOR.name)
    template_root = root / "skills/story-setup/references/templates"
    shutil.copytree(source_agents, template_root / "agents")
    (template_root / "CLAUDE.md.tmpl").write_text(
        "# Fixture instructions\n", encoding="utf-8"
    )
    return run(str(scripts / OPENCODE_GENERATOR.name), cwd=root)


def prepare_opencode_root(root: Path, source_agents: Path) -> Path:
    result = run_opencode_fixture(root, source_agents)
    assert result.returncode == 0, result.stdout + result.stderr
    return root / "skills/story-setup/references/opencode"


def test_opencode_runtime(cli: str) -> None:
    """Exercise the real OpenCode 2.x tool registry through `opencode run --agent`.

    OpenCode 2.x drops every tool whose last matching rule is a blanket deny from the tool list
    it sends to the model, so the tool names the mock model receives are the runtime verdict —
    except `skill` and Code Mode tools since 2.2, which are checked by calling them (see below).
    A few scripted tool calls then prove that allowed tools really execute and denied ones don't.
    """
    with tempfile.TemporaryDirectory(prefix="opencode-agent-permissions-") as tmp:
        root = Path(tmp).resolve()
        source = root / "sources"
        for name, declaration in {
            "reader": "tools: [Read]",
            "glob-only": "tools: [Read, Glob, Grep]\ndisallowedTools: [Read, Grep]",
            "inherit-minus-glob": "disallowedTools: [Glob, Write, Edit, Bash]",
            "writer": "tools: [Read, Write]\ndisallowedTools: [Edit, Bash]",
            "shell": "tools: [Read, Bash]",
            "empty": "tools: []",
        }.items():
            write_raw_agent(source, name, declaration)
        generated = prepare_opencode_root(root / "generator", source)
        project = root / "project"
        shutil.copytree(generated / "agents", project / ".opencode/agents")
        shutil.copytree(OPENCODE_BASELINE / "agents", project / ".opencode/agents", dirs_exist_ok=True)
        (project / "canary.txt").write_text("PERMISSION_CANARY\n", encoding="utf-8")
        probe_skill = project / ".opencode/skills/probe/SKILL.md"
        probe_skill.parent.mkdir(parents=True)
        probe_skill.write_text("---\nname: probe\ndescription: Permission probe.\n---\n\nSKILL_CANARY\n", encoding="utf-8")
        # OpenCode 从当前目录向上找到项目根为止发现 .opencode/；项目根由 git 仓库界定。
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        home = root / "home"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("OPENCODE_", "ANTHROPIC_", "OPENAI_", "XDG_"))}
        env["HOME"] = str(home)
        for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
            env[f"XDG_{kind}_HOME"] = str(home / kind.lower())
        # `opencode run` 取 $PWD 作会话目录；subprocess 的 cwd= 不改继承来的 PWD，不显式设就会跑到调用方目录。
        env["PWD"] = str(project)
        mock_log = root / "mock-requests.jsonl"
        mock_script = root / "mock-script.json"
        mock = subprocess.Popen(
            ["node", str(REPO_ROOT / "scripts/opencode-mock-llm.mjs")],
            env={**env, "MOCK_LOG": str(mock_log), "MOCK_SCRIPT": str(mock_script)},
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            port = int(mock.stdout.readline())
            config_dir = home / "config/opencode"
            config_dir.mkdir(parents=True)
            (config_dir / "opencode.json").write_text(json.dumps({
                "providers": {"mock": {
                    "name": "Mock",
                    "package": "@opencode/ai/providers/openai-compatible",
                    "settings": {"baseURL": f"http://127.0.0.1:{port}/v1", "apiKey": "fixture"},
                    "models": {"probe": {"name": "probe"}},
                }},
            }), encoding="utf-8")

            # 后台服务默认监听固定端口，开发机上已有 OpenCode 服务时会撞端口：给隔离 HOME 钉一个空闲端口。
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                service_port = probe.getsockname()[1]
            subprocess.run([cli, "service", "set", "port", str(service_port)], env=env, check=True,
                           capture_output=True, timeout=60)
            # location 的 agent 是异步加载的，冷启动的服务上 `run --agent` 会先于加载报 Agent not found。
            # 先把后台服务预热到能列出全部 agent，之后每次 run 都复用这个服务。
            expected_agents = {path.stem for path in (project / ".opencode/agents").glob("*.md")}
            for _ in range(60):
                listed = subprocess.run(
                    [cli, "debug", "agents"], cwd=project, env=env, text=True, capture_output=True, timeout=60,
                )
                try:
                    if expected_agents <= {item.get("id") for item in json.loads(listed.stdout)}:
                        break
                except json.JSONDecodeError:
                    pass
                time.sleep(1)
            else:
                raise AssertionError(f"OpenCode never listed the fixture agents: {listed.stdout}{listed.stderr}")

            def run_agent(name: str, calls: list[dict[str, object]] | None = None) -> tuple[set[str], str]:
                mock_script.write_text(json.dumps(calls or []), encoding="utf-8")
                mock_log.write_text("", encoding="utf-8")
                result = subprocess.run(
                    [cli, "run", "--agent", name, "--model", "mock/probe", "go"],
                    cwd=project, env=env, text=True, capture_output=True, timeout=120,
                    stdin=subprocess.DEVNULL,  # run 会把非 TTY 的 stdin 读作消息，继承管道会一直等 EOF
                )
                assert result.returncode == 0, (name, result.stdout + result.stderr)
                rows = [json.loads(line) for line in mock_log.read_text(encoding="utf-8").splitlines() if line]
                tools = {tool["function"]["name"] for row in rows for tool in row["body"].get("tools") or []}
                results = [
                    content if isinstance(content := message.get("content"), str) else json.dumps(content, ensure_ascii=False)
                    for row in rows
                    for message in row["body"].get("messages", [])
                    if message.get("role") == "tool"
                ]
                return tools, "\n".join(results)

            # 2.2 起有两类工具不再由列表裁决，只能看调用：
            # - skill 按被加载的 skill 逐个判权限；2.2 给每个 agent 追加了针对浏览器 skill 的规则，
            #   skill 的最后一条匹配规则不再是全局 deny，所以它总在列表里，调用时仍被 "*" deny 拦下。
            # - execute 被拒时，Code Mode 工具直接暴露（OpenCode #59315）；opencode_worktree_remove
            #   走 edit 权限，只要 agent 有任何 edit allow 就会出现。
            def visible(name: str, tools: set[str]) -> set[str]:
                if "opencode_worktree_remove" in tools:
                    tools.discard("opencode_worktree_remove")
                    tools.add("edit")
                return tools

            tools = visible("reader", run_agent("reader")[0])
            assert tools == {"read"}, tools
            tools = visible("glob-only", run_agent("glob-only")[0])
            assert tools == {"glob"}, tools
            raw, _ = run_agent("inherit-minus-glob")
            if "skill" in raw:  # 继承全部工具的对照组确实能加载 probe，证明上面的拒绝不是因为 skill 没被发现
                _, results = run_agent("inherit-minus-glob", [{"name": "skill", "arguments": {"id": "probe"}}])
                assert "SKILL_CANARY" not in results, results
            tools = visible("inherit-minus-glob", raw)
            assert {"read", "grep"} <= tools and not tools & {"glob", "write", "edit", "patch", "shell"}, tools
            tools, _ = run_agent("writer", [
                {"name": "write", "arguments": {"path": "created.txt", "content": "CREATED"}},
            ])
            tools = visible("writer", tools)
            assert {"read", "write", "edit"} <= tools <= {"read", "write", "edit", "patch"}, tools
            assert (project / "created.txt").read_text(encoding="utf-8") == "CREATED"
            tools, results = run_agent("shell", [
                {"name": "shell", "arguments": {"command": "printf SHELL_OK", "description": "Fixture shell control"}},
            ])
            tools = visible("shell", tools)
            assert tools == {"read", "shell"}, tools
            assert "SHELL_OK" in results, results
            tools = visible("empty", run_agent("empty")[0])
            assert tools == set(), tools
            print("  OpenCode fixtures: reader/glob-only/inherit-minus-glob/writer/shell/empty match capabilities")
            assert (project / "canary.txt").read_text(encoding="utf-8") == "PERMISSION_CANARY\n"
        finally:
            subprocess.run([cli, "service", "stop"], env=env, capture_output=True, timeout=60)
            mock.terminate()
            mock.wait(timeout=10)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode", required=True, help="OpenCode 2.x executable for real tool permission checks")
    args = parser.parse_args()
    test_opencode_runtime(str(Path(args.opencode).resolve()))
    print("PASS: OpenCode agent permissions derive from canonical capabilities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
