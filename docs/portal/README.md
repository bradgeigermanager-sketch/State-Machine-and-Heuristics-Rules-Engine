# Workflow & Template Library Portal

A static, read-only browser for public framework resources.

## Collections

The portal indexes files from these repository directories at runtime:

- `workflow-generator/templates/`
- `workflow-generator/examples/`
- `workflow-generator/specifications/`
- `workflow-generator/schemas/`
- `workflow-generator/ontology/`

It uses the GitHub Contents API to list files and raw.githubusercontent.com to display source. No workflow or procedure is executed in the browser. The portal is a source browser, not an execution console.

## Local preview

Serve this directory with any static HTTP server. Opening the HTML file directly may prevent API fetches due to browser origin restrictions.

## Deployment

The Pages workflow deploys on pushes to `main` that change portal or catalog source files. Configure repository Settings → Pages → Build and deployment → Source: GitHub Actions. The repository currently reports Pages as disabled; a repository administrator must enable this setting. The deployment workflow does not publish this draft branch automatically.

## Security and scope

- The portal is read-only and uses public repository content.
- It does not request tokens, write to GitHub, or invoke workflow actions.
- Content is rendered as text, not interpreted as HTML or executed.
- Resource availability follows the `main` branch after changes are merged.
