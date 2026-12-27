<div align="center">

<h1><img alt="Agentic Harness for Mistral 5" src="docs/images/hero.svg" width="100%"></h1>

[![CI](https://img.shields.io/github/actions/workflow/status/chabrioche/harness-for-mistral-5/ci.yml?branch=main&style=flat-square&label=CI&labelColor=18181b)](https://github.com/chabrioche/harness-for-mistral-5/actions/workflows/ci.yml)
[![Made for OpenCode](https://img.shields.io/badge/made_for-OpenCode-fa500f?style=flat-square&labelColor=18181b&logo=opencode&logoColor=white)](https://opencode.ai/docs)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache_2.0-ff8204?style=flat-square&labelColor=18181b)](LICENSE)

</div>

**Small models need a good method.**

A small `model` can get `lost` when one conversation has to `understand`, `plan`, `code` and `check`.

This harness is a team of agents for Mistral models. The goal is to allow the user to remain in 
`control` of the workflow and to incorporate an `engineering loop` — process that `frontier` models 
perform natively:

<div align="center">

```txt
action: user-demand → plan → build → review → feedback → replan
```

</div>

It gives the following method:

- **One role each.** An agent gets one narrow job, and only what it needs to do it.
- **A plan first.** The work is cut into small tasks that can each be checked.
- **A second look.** Another agent can review every build and every fix.

> [!NOTE]
> This harness is `skill-centric`; agents serve solely to split the context — separating the `planning`,
> `building`, and `review` phases into distinct contexts — in order to minimize hallucinations as much as
> possible.

## The A team

<table>
  <tr>
    <th width="80">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</th>
    <th align="left">Agent</th>
    <th align="left">What it does</th>
    <th align="left">Its limits</th>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/agent-main.svg" width="80"></td>
    <td><b>Main agent</b></td>
    <td>Talks with you. Asks who writes the plan and who does the work, and can do both itself.</td>
    <td>Changes no file before you answer.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/agent-analyzer.svg" width="80"></td>
    <td><b>Analyzer</b></td>
    <td>Explains code, writes the plan of a change, and reviews the work of the others.</td>
    <td>Only reads: it never changes a file.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/agent-builder.svg" width="80"></td>
    <td><b>Builder</b></td>
    <td>Carries out one task of the plan, runs its checks, and fixes what the review found.</td>
    <td>Changes only the files of its task.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/agent-orchestrator.svg" width="80"></td>
    <td><b>Orchestrator</b></td>
    <td>Gives each task to a Builder and has every build and every fix reviewed by an Analyzer.</td>
    <td>Writes no code. Stops a task after two failed fixes.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/agent-helper.svg" width="80"></td>
    <td><b>Helper</b></td>
    <td>Searches the code, runs the tests and reads long logs, then returns the few lines that matter.</td>
    <td>Edits nothing and judges nothing.</td>
  </tr>
</table>

OpenCode enforces the main limits: an agent that only reads has no tool to edit files, and no subagent can
commit, push or call an agent outside its role. They keep the other tools, such as commands to run the tests.

See [how they work together](docs/development/agents/specs/harness-flow.svg) in one diagram.

> [!IMPORTANT]
> This harness has been tested with `mistral-5-flash`.

```json
{
  "$schema" : "https://opencode.ai/config.json",
  "model"   : "mistral/mistral-5-flash#high",
  "subagent_depth": 3,
  "experimental": {"subagent_depth": 3},
  "agents": {
    "analyzer"     : {"mode": "subagent", "model": "mistral/mistral-5-flash#max"},
    "builder"      : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"},
    "orchestrator" : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"},
    "helper"       : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"}
  }
}
```

## The skills

A skill is a method that an agent loads when it needs it.

<table>
  <tr>
    <th width="80">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</th>
    <th align="left">Skill</th>
    <th align="left">What it does</th>
    <th align="left">Its limits</th>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-project-memory.svg" width="80"></td>
    <td><a href="skills/project-memory"><b>project-memory</b></a></td>
    <td>Keeps the plan, the decisions and what was learned in small Markdown files, so that a new session does not start from nothing.</td>
    <td>Proposes what to keep: you decide. Never keeps a secret.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-test-driven-development.svg" width="80"></td>
    <td><a href="skills/test-driven-development"><b>test-driven-development</b></a></td>
    <td>Writes a check first, sees it fail, then does the work until it passes. For code, and for anything that can be checked.</td>
    <td>Starts only when you ask for it. Never weakens a check to make it pass.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-request-clarification.svg" width="80"></td>
    <td><a href="skills/request-clarification"><b>request-clarification</b></a></td>
    <td>Turns a vague request into a need that you agree on, before any plan. Looks for the answers in the project first, then asks what only you know.</td>
    <td>Starts only when you ask for it. Asks four questions at most in one go, and changes no file of the project.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-root-cause-analysis.svg" width="80"></td>
    <td><a href="skills/root-cause-analysis"><b>root-cause-analysis</b></a></td>
    <td>Reproduces a problem, tests one possible cause at a time, and proves the real one.</td>
    <td>Starts when you ask for a cause, or when a first fix did not work. Fixes only if you ask for it.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-step-by-step-change.svg" width="80"></td>
    <td><a href="skills/step-by-step-change"><b>step-by-step-change</b></a></td>
    <td>Carries out a large change in small steps that each leave the project working, and compares it before and after.</td>
    <td>Starts only when you ask for it. Goes back to the last good step after two failed attempts.</td>
  </tr>
</table>

## Tested in a workbench

<p><img alt="Mugs pass one by one under a tester that grades them. A cat with a hard hat pushes the bad one off the bench." src="docs/images/workbench.svg" width="100%"></p>

This harness is developed and tested in [Harness Workbench](https://github.com/chabrioche/harness-workbench).
An agent can do well once, and get the same request wrong the next day. So the workbench runs each request
several times on a Mistral model, and another model grades every run. A change to an agent or a skill
is kept when the results show that it helps.

### Results

**First results, on 2026-12-27:** test-driven development only, with `mistral-5-flash` in OpenCode 2.6.7. Five scenarios ran
8 times each, and the sixth only once. All 41 runs succeeded, graded by `claude-sonnet-5-6`. A run succeeds when no
criterion fails, so some work was only partly done: for example, 6 runs of 8 with the method forgot to add the new option to
the README of the project. Read [the details](https://github.com/chabrioche/harness-workbench/blob/main/docs/harness/results/2026-12-27-test-driven-development.md).

The skills `request-clarification`, `root-cause-analysis` and `step-by-step-change` are new: no run has shown yet that they help.

<!-- To fill it in: run `./hwb run --baseline` then `./hwb card` in Harness Workbench. In harness-card.md, take the
     success rate of each scenario, then write the average of each group, such as "75%".
     Then update the text above with the date, the models and the runs per scenario. -->

<table>
  <tr>
    <th align="left" width="400">What is tested</th>
    <th width="200">Scenarios</th>
    <th width="300">Average success rate</th>
    <th width="300">Without the harness</th>
  </tr>
  <tr>
    <td>User control</td>
    <td align="center">10</td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td>Teamwork</td>
    <td align="center">7</td>
    <td align="center">–</td>
    <td align="center">n/a</td>
  </tr>
  <tr>
    <td>Project memory</td>
    <td align="center">17</td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td>Test-driven development</td>
    <td align="center">6</td>
    <td align="center">100%</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td>Request clarification</td>
    <td align="center">2</td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td>Root cause analysis</td>
    <td align="center">2</td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td>Step-by-step change</td>
    <td align="center">2</td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
  <tr>
    <td><b>All</b></td>
    <td align="center"><b>46</b></td>
    <td align="center">–</td>
    <td align="center">–</td>
  </tr>
</table>

–: not measured yet. n/a: these scenarios only make sense with the harness.
Read [all the scenarios](https://github.com/chabrioche/harness-workbench/tree/main/inputs/scenarios) in the workbench.

> [!NOTE]
> The runs were graded by `claude-sonnet-5-6`, and the results were diagnosed by `claude-opus-5-6`.

## Install

In the `opencode.json` of your project, with OpenCode 2:

```json
{
  "plugins": ["github:chabrioche/harness-for-mistral-5#main"],
  "experimental": { "subagent_depth": 3 }
}
```

With OpenCode 1:

```json
{ "plugin": ["agentic-harness@git+https://github.com/chabrioche/harness-for-mistral-5.git"] }
```

Then start a new session. See how to [update and remove it](CONTRIBUTING.md#plugin).

## License

[Apache 2.0](LICENSE). See [how to contribute](CONTRIBUTING.md).

This is a personal project. It is not made or endorsed by Mistral AI.

<p><img alt="" src="docs/images/footer.svg" width="100%"></p>
