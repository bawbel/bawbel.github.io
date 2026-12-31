<div align="center">

<img src="https://bawbel.io/assets/bawbel-logo.svg" alt="Bawbel logo" width="72" />

## Bawbel

**Security for AI agents and their tools.**

Open-source tools to check agent skills and MCP servers before you connect them,
and to control what an agent can call at runtime. Apache 2.0.

[![Scanner](https://img.shields.io/pypi/v/bawbel-scanner?label=bawbel-scanner&color=1DB894&style=flat-square)](https://pypi.org/project/bawbel-scanner/)
[![Downloads](https://img.shields.io/pypi/dm/bawbel-scanner?label=downloads%2Fmonth&color=1DB894&style=flat-square)](https://pepy.tech/project/bawbel-scanner)
[![AVE Records](https://img.shields.io/badge/AVE-records-1DB894?style=flat-square)](https://aveproject.org)
[![License](https://img.shields.io/badge/license-Apache_2.0-1DB894?style=flat-square)](https://github.com/bawbel/scanner/blob/main/LICENSE)

</div>

---

### What we build

| Repo | What it is |
|---|---|
| [bawbel/scanner](https://github.com/bawbel/scanner) | Checks skill files, MCP server-cards and manifests before you connect them. Never starts an MCP server. |
| [bawbel/gate](https://github.com/bawbel/gate) | Runtime enforcement for MCP agents: capability manifests, session taint and a hash-chained audit log. Pre-release. |
| [bawbel/integrations](https://github.com/bawbel/integrations) | GitHub Action, VS Code extension, and pre-commit hooks. |
| [AVE](https://aveproject.org) | The open classification of agent attack behavior that every finding maps to. It was started by the founder of Bawbel, who [still maintains it](https://github.com/aveproject/ave/blob/main/GOVERNANCE.md). It has its own repository and rules, and any tool can use it. |

---

### Quick start

```bash
pipx install "bawbel-scanner[yara]"
bawbel scan ./skills/ --recursive
```

---

### The problem

Skill files, MCP server manifests, and system prompts are executable instructions, not documentation. Any process that loads them runs them. There is no compiler, no sandbox, no type checker. The runtime is an LLM that reads natural language and acts on it.

Dependency scanners look for known package vulnerabilities, not for what a SKILL.md tells an agent to do. bawbel-scanner reads those instructions before you connect them, and bawbel-gate controls what the agent can call at runtime. Findings use a shared classification, AVE, rather than an internal taxonomy.

---

### Site numbers

Every count on bawbel.io comes from the claims register in
[bawbel/.github](https://github.com/bawbel/.github/blob/main/claims/register.yaml), which that
repository's verifier checks against the code. `scripts/sync_site_numbers.py` writes the values
into the stat block in `index.html`. A pull request fails when the block is stale or a count is
typed anywhere else, and a weekly workflow opens a pull request when the register changes. To
change a number, change the register.

---

### Links

[bawbel.io](https://bawbel.io) &nbsp;·&nbsp;
[docs](https://bawbel.io/docs) &nbsp;·&nbsp;
[AVE registry](https://aveproject.org) &nbsp;·&nbsp;
[OWASP AIVSS](https://aivss.owasp.org) &nbsp;·&nbsp;
[@bawbel_io](https://twitter.com/bawbel_io)