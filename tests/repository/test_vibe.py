"""Tests of the Mistral Vibe files: the links, and the settings of each agent.

Run: python3 -m unittest discover -s tests/repository -v
"""

import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# The tools of Vibe that match a tool of OpenCode.
TOOLS = {"edit": ["edit", "write_file"], "question": ["ask_user_question"]}


class Vibe(unittest.TestCase):
    def test_links(self):
        self.assertEqual((ROOT / ".vibe/skills").readlink(), Path("../skills"))
        for folder, extension in {"agents": "toml", "prompts": "md"}.items():
            links = {link.name: link.readlink() for link in (ROOT / ".vibe" / folder).iterdir()}
            self.assertEqual(links, {file.name: Path("../../agents") / file.name
                                     for file in (ROOT / "agents").glob(f"*.{extension}")})

    def test_models_are_those_of_opencode(self):
        opencode = json.loads((ROOT / ".opencode/opencode.json").read_text(encoding="utf-8"))
        config = tomllib.loads((ROOT / ".vibe/config.toml").read_text(encoding="utf-8"))
        [model] = config["models"]
        # OpenCode uses the short name of the model, Vibe the full one.
        self.assertEqual((model["name"], config["active_model"]), ("mistral-5-0-flash", model["alias"]))
        self.assertEqual(opencode["model"], f"mistral/mistral-5-flash#{model['thinking']}")
        for name, agent in opencode["agents"].items():
            vibe = tomllib.loads((ROOT / f"agents/{name}.toml").read_text(encoding="utf-8"))
            self.assertEqual(vibe["active_model"], model["alias"])
            self.assertEqual(agent["model"], f"mistral/mistral-5-flash#{vibe['thinking']}")

    def test_settings_match_the_agents(self):
        agents = {path.stem for path in (ROOT / "agents").glob("*.md")}
        self.assertEqual({path.stem for path in (ROOT / "agents").glob("*.toml")}, agents)
        for name in agents:
            with self.subTest(name):
                text = (ROOT / f"agents/{name}.md").read_text(encoding="utf-8")
                permission = json.loads(re.search(r"^permission:\n((?: +.*\n)+)", text, re.M)[1])
                agent = tomllib.loads((ROOT / f"agents/{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual((agent["agent_type"], agent["system_prompt_id"]), ("subagent", name))
                self.assertIn(f"\ndescription: {agent['description']}\n", text)
                self.assertLessEqual(len(agent["description"]), 300)
                self.assertEqual(agent["disabled_tools"], [tool for key, tools in TOOLS.items()
                                                           if permission.get(key) == "deny" for tool in tools])
                self.assertEqual(agent["tools"]["bash"]["denylist"],
                                 [command.removesuffix(" *") for command in permission["bash"]])


if __name__ == "__main__":
    unittest.main()
