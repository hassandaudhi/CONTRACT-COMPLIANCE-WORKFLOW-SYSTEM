from __future__ import annotations

import os
from typing import Optional

import orjson

CHECKPOINT_DIR = "checkpoints"


class CheckpointManager:
    """Persists and loads graph state as JSON files keyed by thread_id."""

    def __init__(self, directory: str = CHECKPOINT_DIR) -> None:
        self.directory = directory
        os.makedirs(directory, exist_ok=True)

    def save(self, thread_id: str, state: dict) -> None:
        path = os.path.join(self.directory, f"{thread_id}.json")
        with open(path, "wb") as f:
            f.write(orjson.dumps(state, option=orjson.OPT_INDENT_2))

    def load(self, thread_id: str) -> Optional[dict]:
        path = os.path.join(self.directory, f"{thread_id}.json")
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return orjson.loads(f.read())


# Singleton used across CLI and FastAPI
checkpoint_manager = CheckpointManager()
