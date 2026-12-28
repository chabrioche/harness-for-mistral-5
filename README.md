<div align="center">

<h1><img alt="Agentic Harness for Mistral 5" src="docs/images/hero.svg" width="100%"></h1>

<a href="https://github.com/chabrioche/harness-for-mistral-5/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/chabrioche/harness-for-mistral-5/actions/workflows/ci.yml/badge.svg?branch=main" height="26"></a>
<a href="https://docs.mistral.ai/vibe/code/overview"><img alt="Made for Mistral Vibe" src="docs/images/badges/made-for.svg" height="26"></a>
<a href="https://opencode.ai/docs"><img alt="Made for OpenCode v2" src="docs/images/badges/made-for-opencode-v2.svg" height="26"></a>
<a href="LICENSE"><img alt="License: Apache 2.0" src="docs/images/badges/license.svg" height="26"></a>

<a href="docs/development/skills/specs/synthesizable-rtl-specs.md"><img alt="RTL in SystemVerilog: in progress" src="docs/images/badges/rtl.svg" height="26"></a>
<a href="docs/development/skills/specs/rtl-verification-specs.md"><img alt="RTL verification: not measured yet" src="docs/images/badges/rtl-verification.svg" height="26"></a>
<a href="docs/development/skills/specs/fpga-timing-specs.md"><img alt="FPGA timing: not measured yet" src="docs/images/badges/fpga-timing.svg" height="26"></a>
<a href="docs/development/skills/specs/embedded-c-specs.md"><img alt="embedded C: not measured yet" src="docs/images/badges/embedded-c.svg" height="26"></a>

</div>

**Small models need a good method.**

This is a personal project, not affiliated with Mistral AI.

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

OpenCode and Mistral Vibe enforce the main limits: an agent that only reads cannot use the tools that edit files, and no
subagent can commit, push or call an agent outside its role. They keep the other tools, such as commands to run the
tests. In Vibe, the `auto-approve` policy lifts the ban on commits and pushes.

See [how they work together](docs/development/agents/specs/harness-flow.svg) in one diagram.

> [!IMPORTANT]
> This harness has been tested with `mistral-5-flash`, in OpenCode. In Mistral Vibe, it has not been tested with a real
> model yet.

The settings for OpenCode (those for Mistral Vibe are in [`.vibe/config.toml`](.vibe/config.toml) and
`agents/<agent>.toml`):

```json
{
  "$schema" : "https://opencode.ai/config.json",
  "model"   : "mistral/mistral-5-flash#high",
  "experimental": {"subagent_depth": 3},
  "agents": {
    "analyzer"     : {"mode": "subagent", "model": "mistral/mistral-5-flash#max"},
    "builder"      : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"},
    "orchestrator" : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"},
    "helper"       : {"mode": "subagent", "model": "mistral/mistral-5-flash#high"}
  }
}
```

```toml
# Same models as in .opencode/opencode.json. 
# The model of each agent is in agents/<agent-name>.toml.
active_model = "mistral-5-0-flash"

[[models]]
name = "mistral-5-0-flash"
provider = "mistral"
alias = "mistral-5-0-flash"
thinking = "high"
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
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-synthesizable-rtl.svg" width="80"></td>
    <td><a href="skills/synthesizable-rtl"><b>synthesizable-rtl</b></a></td>
    <td>For SystemVerilog and Verilog. Looks for what the lint, the synthesis and the simulation do not report: a sum that wraps, a parameter that the module cannot serve, a signal between two clocks. Brings <a href="skills/synthesizable-rtl/references">reference modules</a>, each with a card of its checks, to copy instead of writing them again: clock crossings, FIFO, memories, arbiter, interrupts, AXI-Stream, and slaves, masters, bridges and crossbars for APB, AHB and AXI.</td>
    <td>Starts when you ask for a change in the RTL. Not for a testbench alone, nor for a driver. <a href="https://github.com/chabrioche/harness-workbench/blob/main/docs/harness/results/2026-12-27-synthesizable-rtl.md">Tested on one project</a>.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-rtl-verification.svg" width="80"></td>
    <td><a href="skills/rtl-verification"><b>rtl-verification</b></a></td>
    <td>Writes benches that check their results themselves, on the values where a design breaks, and proves that each one can fail. Brings a model of bench and a checker of <code>valid</code> and <code>ready</code>.</td>
    <td>For SystemVerilog, without UVM nor formal proof. Not for a change of the design itself. Not measured yet.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-fpga-timing.svg" width="80"></td>
    <td><a href="skills/fpga-timing"><b>fpga-timing</b></a></td>
    <td>Reads a timing report, corrects the cause of a slow path, and writes the constraints of the clocks. Compares the speed before and after.</td>
    <td>Never says that the timing is met without a report after place and route. Tied to no vendor. Not measured yet.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-embedded-c.svg" width="80"></td>
    <td><a href="skills/embedded-c"><b>embedded-c</b></a></td>
    <td>For firmware: data shared with an interrupt, registers, waits that always end, counters that wrap. Brings a ring buffer and a time limit that are already checked.</td>
    <td>Says what was not tried on the real hardware. Not for C on a computer. Not measured yet.</td>
  </tr>
  <tr>
    <td width="80"><img alt="" src="docs/images/skill-commit-message.svg" width="80"></td>
    <td><a href="skills/commit-message"><b>commit-message</b></a></td>
    <td>Writes the message of a commit from what is really staged, as the documentation of Git advises, in the style of the project.</td>
    <td>Starts only when you ask for a commit or its message. Not measured yet.</td>
  </tr>
</table>

In a delivery loop, the plan names the skills of each task, and the Builder and the Analyzer load them.

> [!NOTE]
> "Not measured yet" means that the text, its reference code and its scenarios are ready, but that no run with a Mistral model has shown
> what the skill brings. It is also true of `request-clarification`, `root-cause-analysis` and `step-by-step-change`, and of the reference
> modules of `synthesizable-rtl`, which are newer than its results.

## Tested in a workbench

<p><img alt="Mugs pass one by one under a tester that grades them. A tabby cat with a hard hat pushes the bad one off the bench." src="docs/images/workbench.svg" width="100%"></p>

This harness is developed and tested in [Harness Workbench](https://github.com/chabrioche/harness-workbench).
An agent can do well once, and get the same request wrong the next day. So the workbench runs each request
several times on a Mistral model, and another model grades every run. A change to an agent or a skill
is kept when the results show that it helps. Each run is isolated from the files of the person who starts it.

> [!NOTE]
> The runs were graded by `claude-sonnet-5-6`, and those of `synthesizable-rtl` by `claude-opus-5-6`, which also
> diagnosed the results.

## Install

### OpenCode

It needs OpenCode 2. In the `opencode.json` of your project:

```json
{
  "plugins": ["github:chabrioche/harness-for-mistral-5#main"],
  "experimental": { "subagent_depth": 3 }
}
```

> [!IMPORTANT]
> Keep `subagent_depth` at 3, inside `experimental`. With less, or in another place, OpenCode says nothing, but the delivery loop
> cannot call the Helper.

Then start a new session. See how to [update and remove it](CONTRIBUTING.md#plugin).

> [!NOTE]
> The Mistral Vibe application does not yet support an agentic depth greater than 2; for the time being,
> only OpenCode can be used for this harness. See [issue#1641](https://github.com/mistralai/mistral-vibe/issues/1641).

### Mistral Vibe

Copy `AGENTS.md`, `agents/`, `skills/` and `.vibe/` into your project, trust its folder, then start
a new session. If your project already has a `.vibe/config.toml`, add the settings of this one to it. See [what differs](CONTRIBUTING.md#mistral-vibe).

## License

[Apache 2.0](LICENSE). See [how to contribute](CONTRIBUTING.md).

This is a personal project. It is not made or endorsed by Mistral AI.

<p><img alt="" src="docs/images/footer.svg" width="100%"></p>
