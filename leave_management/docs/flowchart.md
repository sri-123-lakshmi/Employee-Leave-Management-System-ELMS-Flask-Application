# Flowchart: Leave Approval

This folder contains a PlantUML diagram and a plain-text fallback showing the leave approval flow.

Files
- `flowchart.puml` — PlantUML source for the flowchart.
- `flowchart.txt` — ASCII fallback if you can't render PlantUML.

How to render `flowchart.puml`

Option A — using PlantUML jar (local)
1. Download PlantUML (https://plantuml.com/download) and Graphviz (needed for diagrams).
2. Run:

```powershell
# from repository root
java -jar plantuml.jar docs\flowchart.puml
```

This will create `docs/flowchart.png` next to the `.puml` file.

Option B — online PlantUML
- Paste the contents of `flowchart.puml` into https://www.plantuml.com/plantuml/ or other PlantUML online editors to view.

Option C — VS Code
- Install a PlantUML extension (e.g., "PlantUML" by jebbs) and open `flowchart.puml` to preview and export.

If you want, I can render the diagram to PNG/SVG and add it to the repo for you.
