# nand2tetris

This repository contains my implementations and exercises for the
[Nand2Tetris](https://www.nand2tetris.org/) course, from basic logic gates
through the Hack VM and assembly toolchain.

## Repository Structure

- `01/`: basic logic gates (`And`, `Or`, `Mux`, and others).
- `02/`: adder, incrementer, and arithmetic logic unit.
- `03/`: registers and RAM modules.
- `04/`: assembly programs for multiplication and screen output.
- `05/`: memory, CPU, and the Hack computer.
- `06/`: [Hack assembler](06/README.md), which translates `.asm` to `.hack`.
- `07-08/`: [VM translator](07-08/README.md), which translates `.vm` to `.asm`.

## Documentation

- [Project 06 - Hack assembler](06/README.md)
- [Projects 07-08 - VM translator](07-08/README.md)

## Progress

The repository currently ends with Project 08 and the VM translator. The
course and this repository are not complete yet: the Jack language and the
remaining projects will be added later.

## Requirements

- Python 3.10 or newer.
- The Hack emulator or Hack hardware to run `.hack` files.
- No external Python package is required by the current tools.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
