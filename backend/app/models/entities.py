from dataclasses import dataclass


@dataclass
class StoredDocument:
    id: str
    filename: str
    content: str
    chunks: list[str]
