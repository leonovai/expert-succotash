---
name: jspych-reference
description: Look up jsPsych plugin, extension, and API documentation from the latest jsPsych source. Use when implementing jsPsych experiments, choosing plugins, debugging plugin behavior, understanding plugin parameters, comparing plugin variants, or verifying API signatures.
---

# jsPsych Reference Skill

This skill provides access to the latest jsPsych documentation from the upstream repository.

## Source Location

All docs are in `_ref_docs/docs/` (gitignored, cloned from `git@github.com:jspsych/jsPsych.git`).

## When to Use

- Choosing between similar plugins (e.g., `html-keyboard-response` vs `image-keyboard-response`)
- Verifying plugin parameters, defaults, and return values
- Understanding extension capabilities (e.g., mouse-tracking, webgazer)
- Checking API references (jspsych-data, randomization, utils)
- Looking up migration notes when upgrading jsPsych versions
- Understanding tutorial patterns for experiment structure

## Quick Search Patterns

### Find a specific plugin or topic

```bash
# Search by name across all docs
grep -rl "html-keyboard-response" _ref_docs/docs/plugins/

# Read the plugin docs
cat _ref_docs/docs/plugins/html-keyboard-response.md
```

### List all available plugins

```bash
ls _ref_docs/docs/plugins/ | sort
```

### Check for a specific feature or parameter

```bash
# Search all docs for a keyword
grep -rn "stimulus" _ref_docs/docs/plugins/ | head -20
```

## Key Doc Sections

| Section | Path | What's there |
|---------|------|--------------|
| Plugins | `docs/plugins/` | Individual plugin docs (one per .md file) |
| Extensions | `docs/extensions/` | Extension docs + list |
| Reference | `docs/reference/` | jspsych, jspsych-data, randomization, utils, pluginAPI |
| Tutorials | `docs/tutorials/` | Example experiments (rt-task, hello-world) |
| Support | `docs/support/` | Migration guides (v7→v8, v8→latest) |
| Index | `docs/index.md` | Main docs landing page |

## Workflow

1. **Identify the question** — plugin choice? API usage? Migration issue?
2. **Locate relevant docs** — use `ls` for plugins, `grep` for keywords, or read specific files
3. **Read the full doc** — use `read` on the specific `.md` file
4. **Cross-reference** — check related plugins or extensions if the answer isn't clear
5. **Cite the source** — mention which plugin/doc you referenced so the user can verify

## Tips

- The `_ref_docs` is cloned with `--depth 1 --sparse`, so it only has the `docs/` directory
- If something seems missing or outdated, suggest re-running: `cd _ref_docs && git fetch origin && git reset --hard origin/main`
- Plugin docs often include a "See also" section — check those for related plugins
- The `reference/jspsych-pluginAPI.md` covers the core plugin lifecycle methods (`trial`, `handle_data`, etc.)
