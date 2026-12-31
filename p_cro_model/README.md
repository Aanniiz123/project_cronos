# p-cro-model

Phase 1: two SUMO junctions (4-way and T-junction) with traffic lights, zebra crossings, and pedestrians.

Phase 2: random (non-uniform) demand and a sklearn model in `models/` that predicts traffic density (edge occupancy) 10 seconds ahead.

```bash
uv run python main.py
uv run python main.py simulate --junction j1 --gui
uv run python main.py train
uv run python main.py predict
```

See the repository root `AGENTS.md` for layout, CSV schema, and model details.
