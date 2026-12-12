"""Plain-text storage: every record is one line in a text file."""

import os
from pathlib import Path


def data_dir() -> Path:
    default = Path(__file__).resolve().parent.parent / "data"
    return Path(os.environ.get("TRAVEL_DATA_DIR", default))


class LineStore:
    """Reads and writes a text file one record (line) at a time. Indexes are 1-based."""

    def __init__(self, filename: str):
        self.path = data_dir() / filename
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    def read(self) -> list[str]:
        with self.path.open("r", encoding="utf-8") as file:
            return [line.rstrip("\n") for line in file if line.strip()]

    def write(self, lines: list[str]) -> None:
        with self.path.open("w", encoding="utf-8") as file:
            file.writelines(line + "\n" for line in lines)

    def append(self, line: str) -> None:
        with self.path.open("a", encoding="utf-8") as file:
            file.write(line + "\n")

    def get(self, index: int) -> str:
        return self.read()[self._check(index) - 1]

    def replace(self, index: int, line: str) -> None:
        lines = self.read()
        lines[self._check(index, len(lines)) - 1] = line
        self.write(lines)

    def delete(self, index: int) -> str:
        lines = self.read()
        removed = lines.pop(self._check(index, len(lines)) - 1)
        self.write(lines)
        return removed

    def _check(self, index: int, size: int | None = None) -> int:
        size = len(self.read()) if size is None else size
        if not 1 <= index <= size:
            raise IndexError(f"Line {index} does not exist.")
        return index
