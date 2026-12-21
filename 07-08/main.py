import argparse
from pathlib import Path

from vm_translator import VMCodeTranslator


def main():
    parser = argparse.ArgumentParser(
        description="Translate VM code to Hack assembly code"
    )
    parser.add_argument(
        "input_path",
        type=str,
        help="Path to the input .vm file or directory containing .vm files",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Path to the output .asm file",
    )
    parser.add_argument(
        "--no-init",
        action="store_true",
        help="Disable bootstrap code generation (useful for single-file unit tests)",
    )
    args = parser.parse_args()

    if args.output is None:
        p = Path(args.input_path)
        args.output = p.with_suffix(".asm") if p.is_file() else p / f"{p.name}.asm"

    translator = VMCodeTranslator(
        args.input_path, args.output, bootstrap=not args.no_init
    )
    translator.translate()


if __name__ == "__main__":
    main()
