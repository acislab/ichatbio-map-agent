import importlib.resources
from importlib.abc import Traversable

import dotenv

dotenv.load_dotenv()


def resource(*path, text=True) -> str | Traversable:
    file = importlib.resources.files("resources").joinpath(*path)
    if text:
        return file.read_text()
    return file
