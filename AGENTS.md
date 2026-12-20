# Project instructions

This repository contains personal AI skills authored and maintained with Codex.

## Repository layout

- Keep each skill in its own top-level directory, named after the skill using lowercase letters, digits, and hyphens.
- Each skill must contain a `SKILL.md` with YAML frontmatter specifying `name` and `description`. The `name` must match the directory name.
- Keep skill-specific scripts, references, assets, and optional `agents/openai.yaml` inside that skill's directory. Add supporting resources only when they serve the skill's workflow.

## Creating and updating skills

- Use the Codex `skill-creator` skill for creating or updating skills. On this machine, it is located at `C:\Users\bit\.codex\skills\.system\skill-creator\SKILL.md`; on other machines, locate it in the active Codex installation.
- Read its current instructions before authoring a skill. Use its bundled initializer when helpful, with this repository root as the output directory.
- Keep descriptions specific enough for reliable discovery and instructions concise. Link supporting references from the skill where they are needed.
- Preserve existing skill behavior, supported metadata, and invocation settings unless the requested change affects them.
- Keep credentials, machine-local configuration, and generated temporary files out of version control. Use portable paths within skill resources where practical.

## Validation

- Run the `skill-creator` bundled `scripts/quick_validate.py` against each new or modified skill directory.
- Verify that linked resources exist and that any new or changed executable scripts work for their intended inputs.
- Review the resulting changes and keep edits scoped to the requested skills.
