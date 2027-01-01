#!/bin/sh
# tools/test/run.py를 부른다. 사용: zsh tools/test/run.sh [build|defs|logic]
P=python3; $P -c '' 2>/dev/null || P=python   # Windows의 python3는 스토어로 보내는 빈 명령일 수 있다
exec $P "$(dirname "$0")/run.py" "$@"
