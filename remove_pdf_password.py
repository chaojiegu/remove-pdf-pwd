from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    print("Missing dependency: pypdf. Install it with: pip install -r requirements.txt", file=sys.stderr)
    raise SystemExit(2)


DEFAULT_SUFFIX = "_decrypted"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Remove a known password from a PDF and write an unencrypted copy."
    )
    parser.add_argument("file", nargs="?", help="PDF file name or path.")
    parser.add_argument("password", nargs="?", help="PDF password. If omitted, you will be prompted.")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output PDF path. Defaults to '<input>_decrypted.pdf' next to the input file.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the output file if it already exists.",
    )
    parser.add_argument(
        "--suffix",
        default=DEFAULT_SUFFIX,
        help=f"Output suffix used when --output is not set. Default: {DEFAULT_SUFFIX}",
    )
    return parser


def prompt_missing_args(args: argparse.Namespace) -> tuple[str, str]:
    file_name = args.file or input("PDF file: ").strip()
    password = args.password
    if password is None:
        password = getpass.getpass("Password: ")
    return file_name, password


def resolve_input_path(file_name: str) -> Path:
    requested = Path(file_name).expanduser()
    if requested.is_absolute():
        if requested.exists():
            return requested
        raise FileNotFoundError(f"Input file not found: {requested}")

    script_dir = Path(__file__).resolve().parent
    candidates = [
        Path.cwd() / requested,
        script_dir / requested,
        script_dir.parent / requested,
    ]

    seen: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        if candidate.exists():
            return resolved

    locations = ", ".join(str(path.parent.resolve()) for path in candidates)
    raise FileNotFoundError(f"Input file not found: {file_name}. Checked: {locations}")


def build_output_path(input_path: Path, output_arg: Path | None, suffix: str, overwrite: bool) -> Path:
    if output_arg is None:
        output_path = input_path.with_name(f"{input_path.stem}{suffix}{input_path.suffix}")
    elif output_arg.is_absolute():
        output_path = output_arg
    else:
        output_path = (Path.cwd() / output_arg).resolve()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if overwrite or not output_path.exists():
        return output_path

    stem = output_path.stem
    suffix_text = output_path.suffix
    for index in range(2, 1000):
        candidate = output_path.with_name(f"{stem}_{index}{suffix_text}")
        if not candidate.exists():
            return candidate

    raise FileExistsError(f"Could not find an available output file name near: {output_path}")


def remove_password(input_path: Path, password: str, output_path: Path) -> int:
    reader = PdfReader(str(input_path))
    if not reader.is_encrypted:
        raise ValueError(f"Input PDF is not encrypted: {input_path}")

    decrypt_result = reader.decrypt(password)
    if decrypt_result == 0:
        raise ValueError("Password did not unlock the PDF.")

    writer = PdfWriter(clone_from=reader)
    with output_path.open("wb") as output_file:
        writer.write(output_file)

    check_reader = PdfReader(str(output_path))
    if check_reader.is_encrypted:
        raise RuntimeError(f"Output PDF is still encrypted: {output_path}")

    return len(check_reader.pages)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        file_name, password = prompt_missing_args(args)
        input_path = resolve_input_path(file_name)
        output_path = build_output_path(input_path, args.output, args.suffix, args.overwrite)
        page_count = remove_password(input_path, password, output_path)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Status: password removed; pages={page_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
