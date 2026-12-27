// OpenCode plugin: adds the agents, the skills and the rules of AGENTS.md to each session.
// It needs OpenCode 2, which calls setup().
import { readdirSync, readFileSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..")

function readMarkdown(...file) {
  const text = readFileSync(path.join(root, ...file), "utf8").replaceAll("\r\n", "\n")
  const [, header, body] = text.match(/^---\n(.*?)\n---\n(.*)$/s)
  // A description is plain text, or text between double quotes.
  const description = header.match(/^description: (.*)$/m)[1]
  // The permissions of an agent are JSON, which is also valid YAML: no YAML library is needed.
  const permission = header.match(/^permission:\n((?: +.*(?:\n|$))+)/m)?.[1]
  return {
    description: description.startsWith('"') ? JSON.parse(description) : description,
    body: body.trim(),
    permission: permission ? JSON.parse(permission) : {},
  }
}

// OpenCode reads the names of the agent files in a file, but not from a plugin.
const ACTIONS = { bash: "shell", task: "subagent" }

const rules = (permission) =>
  Object.entries(permission).flatMap(([tool, value]) =>
    Object.entries(typeof value === "string" ? { "*": value } : value).map(([resource, effect]) => ({
      action: ACTIONS[tool] ?? tool,
      resource,
      effect,
    })),
  )

const agents = () =>
  readdirSync(path.join(root, "agents"))
    .filter((file) => file.endsWith(".md"))
    .map((file) => ({ name: file.slice(0, -".md".length), ...readMarkdown("agents", file) }))

const skills = () =>
  readdirSync(path.join(root, "skills")).map((name) => ({ name, ...readMarkdown("skills", name, "SKILL.md") }))

async function setup(ctx) {
  await ctx.agent.transform((editor) => {
    for (const { name, description, body, permission } of agents()) {
      editor.update(name, (agent) => {
        agent.mode = "subagent"
        // The user's own settings win. The model is never set here.
        agent.description ??= description
        agent.system ??= body
        // The last rule that matches wins: OpenCode adds the user's rules after these.
        agent.permissions = [...(agent.permissions ?? []), ...rules(permission)]
      })
    }
  })
  await ctx.skill.transform((editor) => {
    for (const { name, description, body } of skills()) {
      if (editor.get(name)) continue
      editor.add({ id: name, name, description, path: path.join(root, "skills", name, "SKILL.md"), content: body })
    }
  })
  const instructions = `The agents folder is ${path.join(root, "agents")}.\n\n${readFileSync(path.join(root, "AGENTS.md"), "utf8")}`
  await ctx.session.hook("context", (event) => {
    event.system.push({ type: "text", text: instructions })
  })
}

export default { id: "agentic-harness", setup }
