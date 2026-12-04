from koruma import plan, ruleset_body


def repo(**kw):
    base = {"name": "x", "private": False, "fork": False, "archived": False}
    return base | kw


def test_public_repo_without_ruleset_gets_ruleset_and_security():
    assert plan(repo(), []) == ["ruleset", "security", "settings"]


def test_public_repo_with_ruleset_skips_ruleset():
    assert plan(repo(), ["main-koruma"]) == ["security", "settings"]


def test_private_repo_gets_no_ruleset():
    assert plan(repo(private=True), []) == ["dependabot", "settings"]


def test_forks_and_archived_repos_are_left_alone():
    assert plan(repo(fork=True), []) == []
    assert plan(repo(archived=True), []) == []


def test_ruleset_blocks_deletion_force_push_unsigned_and_direct_push():
    body = ruleset_body()
    types = {r["type"] for r in body["rules"]}
    assert {"deletion", "non_fast_forward", "required_signatures", "pull_request"} <= types
    assert body["enforcement"] == "active"
    assert body["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]
    assert body["bypass_actors"] == [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]


# --- yeni repolara standart CI dosyaları ---
from koruma import ekosistem, standart_dosyalar, yeni_pin  # noqa: E402

PIN = "a" * 40
ESKI = "b" * 40


def test_ekosistem_needs_a_lock_file():
    assert ekosistem({"pyproject.toml", "uv.lock"}) == "python"
    assert ekosistem({"package.json", "package-lock.json"}) == "node"
    assert ekosistem({"pyproject.toml"}) is None  # uv.lock yoksa paylaşılan CI 'uv sync --locked' ile düşer
    assert ekosistem({"README.md"}) is None


def test_new_public_python_repo_gets_ci_dependabot_and_scorecard():
    files = standart_dosyalar("python", private=False, mevcut=set(), pin=PIN)
    assert set(files) == {".github/workflows/ci.yml", ".github/dependabot.yml", ".github/workflows/scorecard.yml"}
    assert f"python-ci.yml@{PIN}" in files[".github/workflows/ci.yml"]
    assert "package-ecosystem: uv" in files[".github/dependabot.yml"]
    assert files[".github/dependabot.yml"].count("cooldown:") == 2


def test_private_repo_gets_no_scorecard():
    files = standart_dosyalar("node", private=True, mevcut=set(), pin=PIN)
    assert set(files) == {".github/workflows/ci.yml", ".github/dependabot.yml"}
    assert f"node-ci.yml@{PIN}" in files[".github/workflows/ci.yml"]
    assert "package-ecosystem: npm" in files[".github/dependabot.yml"]


def test_existing_files_are_not_replaced():
    mevcut = {".github/workflows/verify.yml", ".github/dependabot.yml"}
    assert set(standart_dosyalar("node", private=False, mevcut=mevcut, pin=PIN)) == {".github/workflows/scorecard.yml"}
    assert standart_dosyalar(None, private=False, mevcut=set(), pin=PIN) == {}


def test_yeni_pin_moves_shared_workflow_refs_to_current_commit():
    eski = f"    uses: baranakgull/.github/.github/workflows/node-ci.yml@{ESKI} # main\n"
    assert yeni_pin(eski, PIN) == f"    uses: baranakgull/.github/.github/workflows/node-ci.yml@{PIN} # main\n"
    assert yeni_pin(f"uses: baranakgull/.github/.github/workflows/node-ci.yml@{PIN}", PIN) is None
    assert yeni_pin(f"uses: actions/checkout@{ESKI}", PIN) is None
