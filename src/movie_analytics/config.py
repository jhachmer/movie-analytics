from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel


class DatabaseConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str


class Config(BaseModel):
    database: DatabaseConfig

    @classmethod
    def from_yaml(cls, config_path: Path) -> Self:
        with open(config_path) as f:
            contents = yaml.safe_load(f)
            return cls(**contents)
