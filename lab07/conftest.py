from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

UPLOAD_RELATIVE_PATH = Path("files") / "lab07-variant08.txt"


@pytest.fixture
def upload_path(tmp_path):
    with TemporaryDirectory(prefix="lab-upload-", dir=tmp_path) as directory:
        path = Path(directory) / UPLOAD_RELATIVE_PATH
        path.parent.mkdir(parents=True)
        yield path.resolve()
