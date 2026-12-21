# Project 06 - Hack Assembler

This assembler translates a Hack assembly program (`.asm`) into 16-bit binary
machine code (`.hack`).

## Files

- `main.py`: command-line entry point.
- `assembler.py`: parsing, validation, symbol resolution, and translation.
- `definitions.py`: data structures, constants, and error types.
- `tables.py`: predefined-symbol and C-instruction tables.

## Usage

From this directory:

```bash
python main.py ../Pong.asm
```

By default, the output replaces the `.asm` extension with `.hack`.

To choose the output file explicitly:

```bash
python main.py ../Pong.asm -o Pong.hack
```

Example from the repository root:

```bash
python 06/main.py Pong.asm -o Pong.hack
```

## How It Works

1. Removes whitespace and `//` comments.
2. Validates A-instructions, C-instructions, and symbol definitions.
3. Resolves predefined symbols (`R0`-`R15`, `SP`, `LCL`, and others).
4. Finds `(LABEL)` declarations and assigns their instruction addresses.
5. Assigns user variables starting at address 16.
6. Translates A-instructions and C-instructions into 16-bit binary words.

## Instruction Format

A-instruction:

```asm
@100
@variable
```

C-instruction:

```asm
D=M+1
0;JMP
MD=D-1;JNE
```

Label definition:

```asm
(LOOP)
```
