# AI Skills

A personal collection of reusable AI skills for OpenAI Codex. Each skill contains focused instructions and, where needed, supporting references, scripts, and assets for a specific workflow.

## Available skills

| Skill | Description |
| --- | --- |
| [Academic Literature Review](academic-literature-review/SKILL.md) | Conduct reproducible literature reviews using scholarly discovery, local PDF collections, or both. Critically synthesize original publications, maintain traceable research records, and produce a cited Word document. |

## Getting started

Clone this repository:

```bash
git clone git@github.com:wangkuner/aiSkills.git
```

Copy the desired skill folder into your Codex skills directory. Include the entire folder so that its references, scripts, and assets remain available.

For example, using Git Bash with the default Codex skills location:

```bash
cd aiSkills
mkdir -p "$HOME/.codex/skills"
cp -r academic-literature-review "$HOME/.codex/skills/"
```

If you use a custom `CODEX_HOME`, use its `skills` directory instead. Review the skill's `SKILL.md` for its workflow and any prerequisites.

In Codex, invoke a skill by name. For example:

> Use $academic-literature-review to review the literature on a specified research topic, preserve the research records, and produce a cited Word document.

## Repository structure

Each top-level skill directory follows the Codex skill format:

```text
skill-name/
├── SKILL.md          # Required skill metadata and instructions
├── agents/           # Optional interface and invocation metadata
├── scripts/          # Optional executable helpers
├── references/       # Optional supporting instructions and documentation
└── assets/           # Optional templates and other resources
```

## Developing skills

Skills are created and maintained using Codex's `$skill-creator` skill. To add a skill, ask Codex to use `$skill-creator` and create the skill in this repository, in a directory named after the skill.

Each skill must include a `SKILL.md` with `name` and `description` in its YAML frontmatter. Add supporting resources as needed and validate new or modified skills with the skill creator's `quick_validate.py` script.

See [AGENTS.md](AGENTS.md) for repository-specific authoring and validation guidelines.

## License

This project is licensed under the [MIT License](LICENSE).
