"""Web API and React frontend: python -m calculator serve"""

import os
from pathlib import Path
from typing import Union

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

from calculator.core import OPERATIONS

DEFAULT_STATIC_DIR = Path(__file__).parent / "static"


class Calculation(BaseModel):
    operation: str
    a: Union[int, float]
    b: Union[int, float]

    @field_validator("operation")
    @classmethod
    def known_operation(cls, value):
        if value not in OPERATIONS:
            raise ValueError(f"unknown operation, choose from {sorted(OPERATIONS)}")
        return value


def create_app(static_dir=None):
    app = FastAPI(title="Calculator")

    @app.get("/api/operations")
    def operations():
        return sorted(OPERATIONS)

    @app.post("/api/calculate")
    def calculate(calc: Calculation):
        try:
            result = OPERATIONS[calc.operation](calc.a, calc.b)
        except ZeroDivisionError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        return {"result": result}

    static_dir = Path(static_dir or os.environ.get("STATIC_DIR") or DEFAULT_STATIC_DIR)
    if static_dir.is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")

    return app


def serve():
    import uvicorn

    uvicorn.run(
        create_app(),
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "8000")),
    )


if __name__ == "__main__":  # pragma: no cover
    serve()
