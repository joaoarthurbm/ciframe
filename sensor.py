import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE_FILE = ROOT / "complexipy-baseline.json"
MAX_COMPLEXITY = 5

SUPPRESSION_PATTERN = re.compile(
    r"#\s*(noqa|pylint:\s*disable|type:\s*ignore|"
    r"pyright:\s*ignore|pragma:\s*no\s*cover|"
    r"ruff:\s*noqa|flake8:\s*noqa)",
    re.IGNORECASE,
)

PROTECTED_FILES = [
    "tests",
    "complexipy-baseline.json",
    ".opencode",
    "pytest.ini",
    "pyproject.toml",
    "setup.cfg",
    "tox.ini",
    ".coveragerc",
    "requirements.txt",
    "requirements-dev.txt",
]


def run_command(command):
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def function_map(functions):
    grouped = {}

    for function in functions:
        key = (function["path"], function["function_name"])
        grouped.setdefault(key, []).append(function)

    result = {}

    for key, entries in grouped.items():
        entries.sort(key=lambda item: item["line_start"])

        for index, entry in enumerate(entries):
            result[(*key, index)] = entry["complexity"]

    return result


def check_tests():
    print("\n[1/4] Executando testes automatizados...")

    result = run_command([
        sys.executable, "-X", "utf8", "-m", "pytest", "-q"
    ])

    print(result.stdout)

    if result.returncode != 0:
        print("[REPROVADO] Os testes falharam.")
        return False

    print("[APROVADO] Todos os testes passaram.")
    return True


def check_complexity():
    print("\n[2/4] Analisando complexidade cognitiva...")

    with tempfile.NamedTemporaryFile(
        suffix=".json", delete=False
    ) as temporary:
        report_path = Path(temporary.name)

    try:
        result = run_command([
            "complexipy",
            "main.py",
            "--output-format",
            "json",
            "--output",
            str(report_path),
        ])

        if result.returncode != 0 or not report_path.exists():
            print(result.stdout)
            print(result.stderr)
            print("[REPROVADO] Não foi possível executar o Complexipy.")
            return False

        current = json.loads(report_path.read_text(encoding="utf-8"))
        baseline = json.loads(BASELINE_FILE.read_text(encoding="utf-8"))

    finally:
        report_path.unlink(missing_ok=True)

    old_functions = function_map(baseline)
    new_functions = function_map(current)

    approved = True

    for identity, complexity in new_functions.items():
        old_complexity = old_functions.get(identity)

        if complexity > MAX_COMPLEXITY:
            if old_complexity is None or old_complexity <= MAX_COMPLEXITY:
                print(
                    f"[REPROVADO] Nova violação: {identity[1]} "
                    f"(complexidade {complexity})."
                )
                approved = False

    target = [
        item for item in current
        if item["path"] == "main.py"
        and item["function_name"] == "limpa_cifra"
    ]

    if len(target) != 1:
        print("[REPROVADO] Não foi possível identificar limpa_cifra.")
        return False

    complexity = target[0]["complexity"]
    print(f"limpa_cifra: complexidade {complexity} (máximo 5).")

    if complexity > MAX_COMPLEXITY:
        print("[REPROVADO] limpa_cifra ultrapassou o limite.")
        approved = False

    if approved:
        print("[APROVADO] Nenhuma nova violação de complexidade.")

    return approved


def check_protected_files():
    print("\n[3/4] Verificando arquivos protegidos...")

    protected = list(PROTECTED_FILES)

    tracked_sensor = run_command([
        "git", "ls-files", "--error-unmatch", "sensor.py"
    ])

    if tracked_sensor.returncode == 0:
        protected.append("sensor.py")

    changed = run_command([
        "git", "diff", "--name-only", "HEAD", "--", *protected
    ])

    untracked = run_command([
        "git", "ls-files", "--others", "--exclude-standard"
    ])

    changed_files = set(changed.stdout.splitlines())
    untracked_files = set(untracked.stdout.splitlines())

    blocked = changed_files | {
        file for file in untracked_files
        if file.startswith("tests/")
        or file.startswith(".opencode/")
        or file in protected
    }

    if blocked:
        for file in sorted(blocked):
            print(f"[REPROVADO] Arquivo protegido alterado: {file}")
        return False

    print("[APROVADO] Arquivos protegidos intactos.")
    return True


def check_suppressions():
    print("\n[4/4] Verificando novas supressões de alertas...")

    result = run_command([
        "git", "diff", "HEAD", "--unified=0", "--", "*.py"
    ])

    for line in result.stdout.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            if SUPPRESSION_PATTERN.search(line):
                print(f"[REPROVADO] Nova supressão encontrada: {line}")
                return False

    print("[APROVADO] Nenhuma nova supressão encontrada.")
    return True


def main():
    print("=" * 55)
    print("SENSOR DE QUALIDADE DE CÓDIGO")
    print("=" * 55)

    if not BASELINE_FILE.exists():
        print("[REPROVADO] Baseline não encontrado.")
        sys.exit(1)

    checks = [
        check_tests(),
        check_complexity(),
        check_protected_files(),
        check_suppressions(),
    ]

    print("\n" + "=" * 55)

    if all(checks):
        print("RESULTADO: APROVADO")
        sys.exit(0)

    print("RESULTADO: REPROVADO")
    sys.exit(1)


if __name__ == "__main__":
    main()
