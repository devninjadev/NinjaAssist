"""Ask for consent before parsing large regular input files in a CLI job."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat

import analysis_io

CSV_WARNING_BYTES = 4 * 1024 * 1024
JSON_WARNING_BYTES = 128 * 1024


class InputConfirmationRequired(ValueError):
    def __init__(self, notice):
        super().__init__(json.dumps(notice, ensure_ascii=False))


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


@contextmanager
def input_consent(tool, files, settings, approved):
    snapshots = {}
    sizes = []
    assignments = []
    for path, kind in files:
        key = os.path.abspath(path)
        info = Path(path).stat()
        limit = analysis_io.MAX_CSV_BYTES if kind == "csv" else analysis_io.MAX_JSON_BYTES
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("expected a regular input file")
        if info.st_size > limit:
            raise ValueError(f"{kind.upper()} exceeds the {limit}-byte input limit; select a smaller input")
        snapshots[key] = _identity(info)
        assignments.append((kind, key, snapshots[key]))
        threshold = CSV_WARNING_BYTES if kind == "csv" else JSON_WARNING_BYTES
        sizes.append(dict(format=kind, bytes=info.st_size, warning_bytes=threshold))

    if any(item["bytes"] > item["warning_bytes"] for item in sizes):
        identity = json.dumps([tool, settings, assignments], sort_keys=True).encode("utf-8")
        job_id = hashlib.sha256(identity).hexdigest()
        if approved != job_id:
            raise InputConfirmationRequired(dict(
                status="input_confirmation_required", tool=tool, inputs=sizes, job_id=job_id,
                message="입력이 커서 읽고 정렬하는 데 시간과 메모리가 많이 들 수 있습니다. "
                        "상세 결과를 대화에 읽으면 토큰 사용량도 늘어납니다. 이 입력으로 진행할까요?"))

    def check(path, info):
        if snapshots.get(os.path.abspath(path)) != _identity(info):
            raise ValueError("input file changed; restart the command to review the new input")

    token = analysis_io.INPUT_GUARD.set(check)
    try:
        yield
    finally:
        analysis_io.INPUT_GUARD.reset(token)
