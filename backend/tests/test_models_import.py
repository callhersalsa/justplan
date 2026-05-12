"""Test that all model files import cleanly and register their tables correctly."""
import importlib
from sqlalchemy import inspect
from app.models import base

modules = [
    "app.models.people",
    "app.models.project",
    "app.models.associations",
    "app.models.approval",
    "app.models.task",
    "app.models.snapshot",
    "app.models.communication",
    "app.models.chatbot",
    "app.models.change_log",
]

def test_models_import():
    for m in modules:
        importlib.import_module(m)

    # Ensure Base has tables registered
    tables = list(base.Base.metadata.tables.keys())
    assert len(tables) > 0, "No tables registered in Base.metadata"

    print("Registered tables:")
    for t in tables:
        print(f" - {t}")

    # Optionally inspect Base to ensure mappings
    inspector = inspect(base.Base)
    assert inspector is not None