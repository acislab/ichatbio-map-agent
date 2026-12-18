import importlib.resources
from importlib.abc import Traversable

import dotenv
import pytest_asyncio

from app_config import reload

dotenv.load_dotenv()
reload()


def resource(*path, text=True) -> str | Traversable:
    file = importlib.resources.files("resources").joinpath(*path)
    if text:
        return file.read_text()
    return file

@pytest_asyncio.fixture
async def process(context):
    async with context.begin_process("Test process") as process:
        yield process