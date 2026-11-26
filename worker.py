"""Console worker bundled beside the windowed miner app."""

import sys


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in {"solo.py", "preflight.py"}:
        raise SystemExit("expected solo.py or preflight.py")
    script = sys.argv[1]
    sys.argv = [script, *sys.argv[2:]]
    if script == "solo.py":
        from solo import main as run
    else:
        from preflight import main as run
    raise SystemExit(run())


if __name__ == "__main__":
    main()
