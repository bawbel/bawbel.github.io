"""Checks that the site names one bawbel-gate release and describes approvals as that release does.

Run: python -m pytest tests -q

GATE_VERSION is the release the pages name. When a new gate release is put on the site, change it
here first: the tests then list every place that still names another version. A recorded run that
is not made again for a release has to say so in its note, and this constant has to be changed on
purpose.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE_VERSION = "0.2.0"

FRONT = ROOT / "index.html"
GATE_PAGE = ROOT / "docs" / "gate" / "index.html"

# "bawbel-gate 0.2.0", "bawbel-gate==0.2.0", with or without a release candidate suffix.
VERSION_MENTION = re.compile(r"bawbel-gate(?:==| )(\d+\.\d+\.\d+[A-Za-z0-9.]*)")
RELEASE_CANDIDATE = re.compile(r"\d+\.\d+\.\d+rc\d+")


def site_files() -> list[Path]:
    """Every page and the README, not the research data, scripts or hidden folders."""
    files = [p for p in ROOT.rglob("*.html") if not any(part.startswith(".") for part in p.relative_to(ROOT).parts)]
    files.append(ROOT / "README.md")
    return sorted(files)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def mentions() -> list[tuple[str, int, str]]:
    found = []
    for path in site_files():
        if "blog" in path.relative_to(ROOT).parts:
            continue  # an article is dated: it keeps the version it was written with
        for number, line in enumerate(read(path).splitlines(), start=1):
            for match in VERSION_MENTION.finditer(line):
                found.append((str(path.relative_to(ROOT)), number, match.group(1)))
    return found


def section(text: str, heading_id: str) -> str:
    """The HTML from <h2 id=heading_id> up to the next <h2>."""
    start = text.index(f'<h2 id="{heading_id}"')
    end = text.find("<h2", start + 1)
    return text[start : end if end != -1 else len(text)]


def test_every_gate_version_on_the_site_is_the_current_release():
    wrong = [f"{name}:{number} says {version}" for name, number, version in mentions() if version != GATE_VERSION]
    assert not wrong, f"expected bawbel-gate {GATE_VERSION} everywhere:\n" + "\n".join(wrong)


def test_the_front_page_and_the_gate_page_both_name_the_release():
    # Guards the check above: a changed wording must not leave it matching nothing.
    names = {name for name, _, _ in mentions()}
    assert "index.html" in names
    assert "docs/gate/index.html" in names


def test_no_release_candidate_label_is_left():
    left = [
        f"{path.relative_to(ROOT)}: {match.group(0)}"
        for path in site_files()
        for match in RELEASE_CANDIDATE.finditer(read(path))
    ]
    assert not left, "release candidate labels left on the site:\n" + "\n".join(left)


def test_install_commands_pin_the_current_release():
    # The closing tag matters: "==0.2.0" is also the start of "==0.2.0rc2".
    gate = read(GATE_PAGE)
    for command in (
        f"pipx install bawbel-gate=={GATE_VERSION}",
        f"uv tool install bawbel-gate=={GATE_VERSION}",
        f"pip install bawbel-gate=={GATE_VERSION}",
        f"pipx install --force bawbel-gate=={GATE_VERSION}",
    ):
        assert f"{command}</code>" in gate, f"the gate page does not show: {command}"
    assert f"pipx install bawbel-gate=={GATE_VERSION}</code>" in read(FRONT)


def test_the_gate_page_says_a_call_without_a_terminal_is_approval_unavailable():
    gate = read(GATE_PAGE)
    enforce = section(gate, "enforce")
    assert "approval_unavailable" in enforce
    # The earlier wording named another reason for the same case.
    assert "resolves to a deny (<code>approval_denied</code>)" not in enforce
    assert "<tr><td><code>approval_unavailable</code></td>" in gate, "the table of deny reasons has no row for it"


def test_the_rule_of_two_text_says_nobody_can_answer_under_an_mcp_client():
    gate = read(GATE_PAGE)
    rule = re.search(r"<h3>The rule of two</h3>.*?</li>", gate, re.S)
    assert rule, "the rule of two item moved"
    assert "approval_unavailable" in rule.group(0)

    front = read(FRONT)
    note = re.search(r'<p class="small muted">Both runs are recorded results.*?</p>', front, re.S)
    assert note, "the note under the recorded runs moved"
    assert "approval_unavailable" in note.group(0)

    front_rule = re.search(r"<h3>The rule of two</h3>.*?</li>", front, re.S)
    assert front_rule, "the rule of two item moved on the front page"
    assert "denies the call at once" in front_rule.group(0)


def test_the_recorded_audit_log_is_consistent_with_its_verify_line():
    # The hashes come from a run and cannot be checked here. What can be checked is that the log
    # shown has the shape of one session and that the count audit verify prints matches it.
    front = read(FRONT)
    chain = re.search(r'<ol class="chain".*?</ol>', front, re.S)
    assert chain, "the audit log list moved"
    items = re.findall(r"<li[^>]*>(.*?)<code>([^<]*)</code></li>", chain.group(0), re.S)
    labels = [label.strip() for label, _ in items]
    hashes = [code for _, code in items]
    assert labels[0] == "session start" and labels[-1] == "session end"
    assert "deny" in labels
    assert all(re.fullmatch(r"[0-9a-f]{6}", code) for code in hashes), hashes
    assert len(set(hashes)) == len(hashes), "two records show the same hash"

    verify = re.search(r'<pre class="chain-ok".*?</pre>', front, re.S)
    assert verify, "the audit verify block moved"
    lines = re.sub(r"<[^>]+>", "", verify.group(0)).splitlines()
    assert lines[0] == "$ bawbel-gate audit verify gate.audit.jsonl"
    assert lines[1] == f"ok: {len(items)} records, chain intact"
    # audit verify prints a second line after the count.
    assert lines[2] == "chain verified: gate.audit.jsonl"


def limits_text() -> str:
    """The Known limits list of the gate page, as one string."""
    return section(read(GATE_PAGE), "limits")


def test_known_limits_say_that_the_first_line_after_a_timed_out_approval_is_lost():
    assert "At a terminal, the first line typed after an approval has timed out is lost" in limits_text()


def test_known_limits_explain_that_a_denied_approval_does_not_say_which_rule_asked():
    limits = limits_text()
    assert "not which rule asked for the approval" in limits
    # The reasons a denied approval is recorded with, and what posture does with such a call.
    for reason in ("approval_denied", "approval_timeout", "approval_unavailable"):
        assert f"<code>{reason}</code>" in limits, reason
    assert "no trifecta trip" in limits
    assert "https://github.com/bawbel/gate/issues/158" in limits


def test_the_pages_keep_the_pre_release_wording():
    # The gate's own README for this release still says pre-release. Change this test on purpose
    # when the gate drops the word.
    assert f"bawbel-gate {GATE_VERSION}, pre-release" in read(GATE_PAGE)
    assert f"<b>bawbel-gate {GATE_VERSION}</b> pre-release" in read(FRONT)
