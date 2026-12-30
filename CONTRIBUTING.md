# Contributing

## Repository tree

The tree shows only the main files and folders.

```
.
├── AGENTS.md                      # Instructions for the default agent
├── README.md                      # Presentation of the project
├── CONTRIBUTING.md                # This file
├── LICENSE                        # Apache 2.0 license
├── agents/                        # The agents: one .md file per agent, and its .toml settings for Mistral Vibe
├── skills/                        # The skills: one folder per skill
│   ├── code-review/               # Reviews with the points of REVIEW.md
│   ├── commit-message/            # Writes the message of a commit from what is staged
│   ├── embedded-c/                # Avoids the faults of firmware that a computer does not show
│   ├── fpga-timing/               # Corrects a slow path, and writes the constraints
│   ├── project-memory/            # Keeps knowledge between sessions
│   ├── request-clarification/     # Makes a vague request clear
│   ├── root-cause-analysis/       # Finds why something goes wrong
│   ├── rtl-verification/          # Writes benches that can fail
│   ├── step-by-step-change/       # Carries out a large change safely
│   ├── synthesizable-rtl/         # Avoids the faults of RTL that no tool reports
│   └── test-driven-development/   # Proves that a change works
├── docs/                          # Specifications
├── tests/                         # Tests of the plugin and of the script
├── scripts/                       # Brings the tested harness here
├── package.json                   # Plugin: description
├── hooks/                         # Plugin: gives the agents, the skills and AGENTS.md to each session
├── .opencode/                     # OpenCode: links and settings
├── .vibe/                         # Mistral Vibe: links and settings
└── .github/                       # Tests on GitHub and issue forms
```

OpenCode finds the agents and skills through the links in `.opencode/`, and Mistral Vibe through those in `.vibe/`.
When you add a skill, you do not need to change these folders. When you add an agent, add its two links in `.vibe/`:

```sh
ln -s ../../agents/<agent-name>.toml .vibe/agents/<agent-name>.toml
ln -s ../../agents/<agent-name>.md .vibe/prompts/<agent-name>.md
```

## Rules

- Write all files in English.
- Edit agents in `agents/` and skills in `skills/`. Do not edit them through the links.
- `AGENTS.md`, `agents/`, `skills/`, `.opencode/` and `.vibe/` come from the workbench. See
  [how they are updated](#update-the-harness).
- `AGENTS.md` must work in any project. Put the rules of this repository here, not in `AGENTS.md`.

## Agent format

An agent is one file: `agents/<agent-name>.md`.

```markdown
---
name: agent-name
description: What the agent does and when to use it.
permission:
  {
    "edit": "deny",
    "bash": { "git push *": "deny" }
  }
---

Instructions of the agent.
```

- Use only `name`, `description` and `permission` in the header.
- `permission` denies the tools that the role never needs. Do not list the tools that are allowed.
  - Write it as JSON, because the plugin reads it too.
  - Use the names `edit`, `bash`, `task` and `question`: the plugin and the tests expect them.
  - The last rule that matches wins: put `"*"` first, then the exceptions.
  - Do not write `"bash": "allow"`. It would replace a user's choice to be asked before each command.
- `name` is the file name without `.md`.
- Do not write a model in the file. Set it in `.opencode/opencode.json`, and in the `.toml` file for Mistral Vibe.

### Settings for Mistral Vibe

Vibe reads the settings of an agent in `.vibe/agents/<agent-name>.toml`, and its instructions in
`.vibe/prompts/<agent-name>.md`. Both are links to the files in `agents/`. When you change the `description` or the `permission` of an agent, change its `.toml` file too:

- `description` is the same text, of 300 characters at most.
- `active_model` and `thinking` follow the model of the agent in `.opencode/opencode.json`. `active_model` is an `alias`
  of `.vibe/config.toml`, which also sets the model of the default agent. Vibe rejects an agent whose model it does not
  know.
- `"edit": "deny"` becomes `edit` and `write_file` in `disabled_tools`, and `"question": "deny"` becomes
  `ask_user_question`.
- `"git push *": "deny"` becomes `git push` in the `denylist` of `[tools.bash]`.

## Skill format

A skill is one folder with a `SKILL.md` file: `skills/<skill-name>/SKILL.md`.

```markdown
---
name: skill-name
description: What the skill does and when to use it.
---

Instructions of the skill.
```

- Use only `name` and `description` in the header.
- `name` is the folder name. Use only lowercase letters, digits and hyphens.
- Put all the files that the skill needs in its folder. Use relative paths.
- A skill must work without network access.
- A skill must not mention or need another skill.

### License and author

- Add a `LICENSE.txt` file to the skill, with the name of the author.
- Copy content from other people only if its license allows it.
  Then add a credit in a `THIRD_PARTY_LICENSES.md` file in the skill.

## Tests

Run the tests after you change a file:

```sh
python3 -m unittest discover -s tests/repository -v
```

The tests do not need network access.
If a program is missing on your computer, the tests that need it are skipped.

### Tests on GitHub

GitHub runs these tests on each pull request.

### Optional: SkillEvaluator

[SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) is a tool from NVIDIA that looks for
quality and security problems in a skill.
You can use it when you add or change a skill.
You need Python 3.12, 3.13 or 3.14. Its first level (tier 1) is free and calls no AI model:

```sh
pip install skillevaluator
skillevaluator validate skills/<skill-name> --tiers 1 --no-llm
```

The tool writes its reports in a `reports/` folder. Do not commit this folder.

Read the results with care, because some alerts are wrong.
They do not block a pull request.

## Update the harness

The harness is changed and tested in [Harness Workbench](https://github.com/chabrioche/harness-workbench), in its
`inputs/harness/` folder, then published here. Once a version is merged there, the maintainer runs:

```sh
python3 scripts/update_from_workbench.py
```

The script takes the harness from the `main` branch of the workbench, commits it here on a new branch and runs the tests.
It never pushes: read the changes, push the branch, then open a pull request. When it is merged, the projects that use the
plugin update themselves.

- It changes only what the harness contains. The README, the documentation and the plugin are left alone.
- It stops when it finds a secret, or a file that was changed here and not in the workbench. When a pull request changes
  such a file here, bring the change to the workbench too.
- It does not notice a file that was deleted here, or put back to an older version: read the changes.
- It does not know whether the version was tested.

## Plugin

This repository is also an OpenCode plugin. `package.json` describes it, and `hooks/opencode.mjs` gives
the agents, the skills and `AGENTS.md` to each session.

- It needs OpenCode 2.
- **Update**: OpenCode does it alone.
- **Remove**: remove the line from `opencode.json`.
- **Permissions**: the user's own settings win over those of the agents. This includes the
  permissions that the user sets for all agents: a global `edit` rule replaces the one of the Analyzer.
- Do not use the plugin in a project that already has a copy of the harness, or in this
  repository: the rules would load twice.
- The plugin is not tested on Windows.

## Nested subagents

In a delivery loop, the Orchestrator calls the Builder and the Analyzer, and they can call the Helper.
OpenCode must allow three levels of agents. `.opencode/opencode.json` sets this, but a plugin cannot: set
`experimental.subagent_depth` to 3 in your `opencode.json`.

If it does not allow them, the harness still works: the default agent calls the Builder and the
Analyzer itself. If they cannot call the Helper, they do its work themselves.

Nothing warns you when the setting is wrong. In OpenCode 2.6.7, with 2, without the setting, or with `subagent_depth` outside
`experimental`, the Builder of a loop does not have the tool that calls the Helper.

## Mistral Vibe

- An agent that was called cannot call another one. The Orchestrator then returns its schedule, and the default agent
  calls the Builder and the Analyzer itself. Only the default agent can call the Helper.
- With the approval policy `auto-approve`, Vibe ignores the `denylist`: only their instructions keep the agents from
  committing or pushing. The tools in `disabled_tools` stay denied.

## Symbolic links on Windows

The links in the tree are symbolic links. On Windows:

1. Turn on Developer Mode, or open the terminal as administrator.
2. Clone the repository with this command:

```sh
git clone -c core.symlinks=true https://github.com/chabrioche/harness-for-mistral-5.git
```
