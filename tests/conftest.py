import io
import zipfile
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def tmp_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("CRYPTO_DATA_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def fixture_zip():
    """fixtures/ 의 CSV 를 메모리 zip 으로 감싸 bytes 로 돌려준다 (아카이브 파일 흉내)."""

    def _make(name: str) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr(name.replace(".csv", "") + ".csv", (FIXTURES / name).read_text())
        return buf.getvalue()

    return _make


@pytest.fixture(autouse=True)
def _isolate_meta_buffer():
    """collector_runs 버퍼는 모듈 전역이라 테스트 사이에 비운다."""
    from collectors import common

    common._meta_buf.clear()
    yield
    common._meta_buf.clear()
