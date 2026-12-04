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
