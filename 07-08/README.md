# Projects 07-08 - VM Translator

This translator converts Hack virtual machine code (`.vm`) into Hack assembly
code (`.asm`). It supports arithmetic operations, memory segments,
branching, functions, and function calls.

## Files

- `main.py`: command-line entry point.
- `vm_translator.py`: VM parser, assembly code writer, and translation engine.
- `asm_instructions.py`: templates for the required Hack instructions.

## Usage

Translate a single VM file:

```bash
python main.py program.vm
```

By default, this command produces `program.asm`.

Translate every `.vm` file in a directory:

```bash
python main.py path/to/directory
```

The default output is then `path/to/directory/directory.asm`.

Choose the output file explicitly:

```bash
python main.py path/to/directory --output program.asm
```

Disable bootstrap code generation. This is useful for isolated translations or
tests:

```bash
python main.py program.vm --no-init
```

## Supported VM Commands

### Arithmetic and Logic

```text
add  sub  neg  eq  gt  lt  and  or  not
```

### Memory Access

```text
push local 5
pop argument 1
push constant 7
push pointer 0
pop static 3
```

Supported segments: `constant`, `local`, `argument`, `this`, `that`, `temp`,
`pointer`, and `static`.

### Branching

```text
label LOOP
goto LOOP
if-goto LOOP
```

Local labels are automatically prefixed with the current function name.

### Functions

```text
function Main.main 2
call Main.main 0
return
```

## Output

The translator generates an `.asm` file that can then be converted to `.hack`
with the assembler from Project 06.
