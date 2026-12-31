# p-cro-model

Phase 1: two SUMO junctions (4-way and T-junction) with traffic lights, zebra crossings, and pedestrians. TraCI writes CSV traces for the next phase.

See the repository root `AGENTS.md` for layout, commands, and CSV schema.

```bash
uv run python main.py
uv run python main.py --gui
uv run python main.py --junction j1 --gui
```
