# Repository rules for coding agents

These apply to every model in this repository. Project folders may add their own `AGENTS.md` with more context.

## Print projects (3MF) are hand-made

- **Never generate a 3MF.** Builds write STLs only. Don't add 3MF export to a `build.py`, Makefile target, `regenerate.toml` step or shared tool, and don't use build123d's `Mesher`, trimesh's `.3mf` export or OpenSCAD's `-o *.3mf` for a deliverable.
- **Don't edit, rewrite or regenerate an existing 3MF.** Each `.3mf` in the repo is a Bambu Studio project the user set up and saved by hand (plates, filament, process settings). Treat it as a source file you don't own. When geometry changes, rebuild the STLs and tell the user to reload them into the project.
- **Don't validate against a 3MF.** Checks run on the STLs or the CAD geometry. The hand-made project may lag behind until the user reloads it.
- **Commit the user's 3MF as-is** when they ask you to commit a project.
