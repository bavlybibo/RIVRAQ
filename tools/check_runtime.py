"""Check the tested runtime pins before reusing an extracted app environment."""
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def runtime_mismatches() -> list[str]:
    constraints = Path(__file__).resolve().parents[1] / 'constraints-runtime.txt'
    problems = []
    for line in constraints.read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        package, expected = line.split('==', 1)
        try:
            actual = version(package)
        except PackageNotFoundError:
            actual = 'missing'
        if actual != expected:
            problems.append(f'{package}: expected {expected}, found {actual}')
    return problems


def main() -> int:
    problems = runtime_mismatches()
    print('\n'.join(problems) if problems else 'RIVRAQ_RUNTIME_PINS=PASS')
    return int(bool(problems))


if __name__ == '__main__':
    raise SystemExit(main())
