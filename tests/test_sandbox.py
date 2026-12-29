"""The real container. Skipped where Docker is missing, for example inside the sandbox that runs ./check for a queue."""

import shutil
import subprocess

import pytest

from the_tutor.judge import judge
from the_tutor.sandbox import IMAGE, MOST_OUTPUT_BYTES, Sandbox, SandboxError


def has_image():
    if not shutil.which("docker"):
        return False
    return (
        subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True, check=False).returncode
        == 0
    )


needs_docker = pytest.mark.skipif(not has_image(), reason="no Docker or no sandbox image here")


@needs_docker
def test_a_program_runs_and_its_exit_code_comes_back():
    ran = Sandbox().run({"program.py": "print('hi')\nraise SystemExit(3)"}, "program")
    assert (ran.exit_code, ran.text) == (3, "hi")


@needs_docker
def test_no_network_no_host_files_no_writing_no_root():
    program = """
import os, pathlib, socket
def tries(action):
    try:
        action()
    except OSError:
        return "refused"
    return "possible"
print(tries(lambda: socket.create_connection(("1.1.1.1", 53), 2)))
print(tries(lambda: pathlib.Path("/lesson/x").write_text("x")))
print(tries(lambda: pathlib.Path("/usr/x").write_text("x")))
print(os.path.exists("/home/parzon"), os.getuid() != 0)
"""
    assert Sandbox().run({"program.py": program}, "program").text.split("\n") == [
        "refused", "refused", "refused", "False True",
    ]  # fmt: skip


@needs_docker
def test_an_endless_loop_and_an_endless_print_end():
    ran = Sandbox().run({"program.py": "while True: pass"}, "program")
    assert ran.timed_out
    assert "stopped" in ran.text
    ran = Sandbox().run({"program.py": "while True: print('x' * 999)"}, "program")
    assert ran.exit_code != 0
    assert len(ran.text) <= MOST_OUTPUT_BYTES + 200


@needs_docker
def test_leaving_early_is_not_success(catalogue):
    for trick in ("import sys; sys.exit(0)", "import os; os._exit(0)"):
        verdict = judge(catalogue["calm-softmax"], trick, Sandbox().run)
        assert not verdict.right


@needs_docker
def test_an_exercise_of_each_kind(catalogue):
    run = Sandbox().run
    assert judge(catalogue["calm-softmax"], catalogue["calm-softmax"].solution, run).right
    assert judge(catalogue["late-names"], "[2,2,2]  [0,1,2]", run).right
    assert not judge(catalogue["late-names"], "[2,2,2] [2,2,2]", run).right


@needs_docker
def test_a_missing_image_is_no_verdict():
    with pytest.raises(SandboxError, match="did not run"):
        Sandbox(image="there-is-no-such-image:0").run({"program.py": ""}, "program")


def test_a_missing_docker_is_no_verdict(monkeypatch):
    monkeypatch.setenv("PATH", "/nowhere")
    with pytest.raises(SandboxError, match="not installed"):
        Sandbox().run({"program.py": ""}, "program")
