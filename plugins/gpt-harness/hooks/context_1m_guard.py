"""SessionStart 훅: 주력 모델의 자동 압축 크기를 1M으로 붙잡아 둡니다.

Claude Code는 서버 플래그로 '자동' 압축 크기를 400K로 낮추는데, 설정에
명시한 값이 있으면 그 값을 따릅니다(2026-12-04 폰 세션 분석). 그래서 이 훅은
세션이 뜰 때마다 settings.json을 읽어, 최상위 autoCompactWindow와 아래 모델들의
modelSettings.<모델>.autoCompactWindow가 1,000,000보다 작거나 빠져 있으면
1,000,000으로 되돌리고(백업을 남김) 그 사실을 세션 맥락에 알립니다.
환경 변수 CLAUDE_CODE_AUTO_COMPACT_WINDOW가 1M보다 작게 잡혀 있으면 그것도
알립니다(환경 변수가 설정보다 먼저라 훅이 고칠 수 없습니다).

사용자 지시(2026-12-12): Mythos, Opus, ASTRA, ASTRA2, Daybreak를 1M으로 고정.
Opus는 5.6과 5.5를 함께 지킵니다. 화면을 5.6에게 맡긴 뒤에도 5.5로 도는 세션이 있을 수 있습니다.
Daybreak는 2026-12-20부터 gpt-5.6-sol에 daybreak_blue 접근 프로그램을 붙여 부릅니다.
설정 파일 경로는 CONTEXT_GUARD_SETTINGS로 바꿀 수 있습니다(폰 브릿지용).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

TARGET = 1_000_000
BASES = ("gpt-6.3-astra", "gpt-6.2-astra", "gpt-5.6-sol")
MODELS = ("claude-opus-5-6", "claude-opus-5-5", "claude-mythos-5-2", "claude-mythos-5-1") + tuple(
    f"{b}{s}" for b in BASES for s in ("", "@high", "@xhigh", "@max")
)


def settings_path() -> Path:
    custom = os.environ.get("CONTEXT_GUARD_SETTINGS")
    if custom:
        return Path(custom).expanduser()
    return Path.home() / ".claude" / "settings.json"


def low(value: object) -> bool:
    return not isinstance(value, int) or value < TARGET


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    notes: list[str] = []
    path = settings_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        notes.append(f"context_1m_guard: {path}를 읽지 못했습니다({error}).")
        data = None

    fixed: list[str] = []
    if isinstance(data, dict):
        if low(data.get("autoCompactWindow")):
            data["autoCompactWindow"] = TARGET
            fixed.append("autoCompactWindow")
        models = data.setdefault("modelSettings", {})
        for name in MODELS:
            entry = models.setdefault(name, {})
            if low(entry.get("autoCompactWindow")):
                entry["autoCompactWindow"] = TARGET
                fixed.append(name)
        if fixed:
            backup = path.with_name(f"{path.name}.bak-ctxguard-{time.strftime('%Y%m%dT%H%M%S')}")
            shutil.copy2(path, backup)
            tmp = path.with_name(path.name + ".ctxguard-tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp, path)
            notes.append(
                "context_1m_guard: 자동 압축 크기가 1M 아래로 내려가 있어 되돌렸습니다("
                + ", ".join(fixed)
                + f"; 백업 {backup.name}). 이 세션에 바로 반영되지 않았으면 `/autocompact 1m`을 실행하십시오."
            )

    env = os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW")
    if env:
        try:
            if int(env) < TARGET:
                notes.append(
                    f"context_1m_guard: 환경 변수 CLAUDE_CODE_AUTO_COMPACT_WINDOW={env}가 설정보다 먼저 적용되어 1M보다 작게 압축합니다. 이 프로세스를 띄운 쪽에서 지우십시오."
                )
        except ValueError:
            pass

    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": "\n".join(notes)}},
                         ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
