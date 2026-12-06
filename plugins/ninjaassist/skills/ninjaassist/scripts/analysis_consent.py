"""Ask for consent before parsing large regular input files in a CLI job."""
from contextlib import contextmanager
import hashlib
import json
import os

import analysis_io

CSV_WARNING_BYTES = 4 * 1024 * 1024
JSON_WARNING_BYTES = 128 * 1024


class InputConfirmationRequired(ValueError):
    def __init__(self, notice):
        super().__init__(json.dumps(notice, ensure_ascii=False))


@contextmanager
def input_consent(tool, files, settings, approved):
    snapshots = {}
    sizes = []
    assignments = []
    for path, kind in files:
        key = os.path.abspath(path)
        limit = analysis_io.MAX_CSV_BYTES if kind == "csv" else analysis_io.MAX_JSON_BYTES
        info = analysis_io.regular_input_info(path, limit)
        snapshots[key] = analysis_io.file_identity(info)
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
        if snapshots.get(os.path.abspath(path)) != analysis_io.file_identity(info):
            raise ValueError("input file changed; restart the command to review the new input")

    token = analysis_io.INPUT_GUARD.set(check)
    try:
        yield
    finally:
        analysis_io.INPUT_GUARD.reset(token)
