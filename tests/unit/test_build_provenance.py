from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from scripts import build_provenance


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def temp_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "ci@example.com")
    _git(repo, "config", "user.name", "CI")
    (repo / "tracked.txt").write_text("baseline\n", encoding="utf-8")
    _git(repo, "add", "tracked.txt")
    _git(repo, "commit", "-qm", "baseline")
    monkeypatch.setattr(build_provenance, "ROOT", repo)
    return repo


def test_untracked_build_artifacts_do_not_mark_the_worktree_dirty(temp_repo: Path) -> None:
    # A build writes an untracked acceptance artifact, mirroring reports/evidence.
    (temp_repo / "reports").mkdir()
    (temp_repo / "reports" / "evidence").mkdir()
    (temp_repo / "reports" / "evidence" / "v3.0.0-linux-deb-acceptance.json").write_text(
        "{}", encoding="utf-8"
    )

    assert build_provenance.worktree_is_dirty() is False


def test_tracked_source_change_marks_the_worktree_dirty(temp_repo: Path) -> None:
    (temp_repo / "tracked.txt").write_text("edited\n", encoding="utf-8")

    assert build_provenance.worktree_is_dirty() is True


def test_build_generated_tracked_paths_do_not_mark_the_worktree_dirty(temp_repo: Path) -> None:
    # Tauri rewrites gen/schemas and the web e2e rewrites evidence screenshots during
    # the build. Those are generated output, not source, so they must not fail
    # formal provenance.
    gen = temp_repo / "web" / "src-tauri" / "gen" / "schemas"
    gen.mkdir(parents=True)
    (gen / "desktop-schema.json").write_text("{}", encoding="utf-8")
    _git(temp_repo, "add", "web/src-tauri/gen/schemas/desktop-schema.json")
    _git(temp_repo, "commit", "-qm", "track generated schema")
    (gen / "desktop-schema.json").write_text("{changed}", encoding="utf-8")

    shots = temp_repo / "reports" / "screenshots" / "v3.0.0-candidate"
    shots.mkdir(parents=True)
    (shots / "web-about.png").write_text("old", encoding="utf-8")
    _git(temp_repo, "add", "reports/screenshots/v3.0.0-candidate/web-about.png")
    _git(temp_repo, "commit", "-qm", "track evidence screenshot")
    (shots / "web-about.png").write_text("new", encoding="utf-8")

    assert build_provenance.worktree_is_dirty() is False
