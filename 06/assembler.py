import re

from definitions import *
from tables import *


def assemble_file(input_file: str, output_file: str):
    """Read the input file and translate its content into binary code saved to the output file"""
    with open(input_file) as src, open(output_file, "w") as dest:
        bin_code, _ = assemble(src.read())
        dest.write(bin_code)


def assemble(code: str) -> tuple[str, dict[str, str]]:
    """Assemble code (prune -> validate -> handle symbols -> translate into binary code)"""
    instructions = prune_and_validate(code)
    symbol_map = replace_symbols(instructions)
    return translate(instructions), symbol_map


def prune_and_validate(code: str) -> list[Instruction]:
    """Prune and validate all the code. Return a tuple containing the instruction list. Raise an error when there is a syntax error in the code"""
    instructions: list[Instruction] = []

    for no, line in enumerate(code.splitlines(), 1):
        pruned_line = prune_line(line)
        if not pruned_line:
            continue  # Empty line after pruning

        instruction = validate_line(pruned_line, no)
        instructions.append(instruction)

    return instructions


def replace_symbols(instructions: list[Instruction]) -> dict[str, str]:
    # Predefined first
    replace_predefined_symbols(instructions)
    # Between brackets
    symbol_map = parse_label_symbols(instructions)
    # After each '@' , replace (label or variable) symbol
    replace_user_symbols(instructions, symbol_map)
    return symbol_map


def translate(instructions: list[Instruction]) -> str:
    """Translate instructions into binary code"""
    bin_code = ""
    for instruction in instructions:
        bin_instruction = translate_line(instruction)
        if bin_instruction:
            bin_code += bin_instruction + "\n"
    return bin_code.rstrip()


def prune_line(line: str) -> str:
    """Remove comment (starting with '//') and remove extra spaces"""
    return re.sub(r"//.*", "", line).strip()


def validate_line(line: str, line_no: int) -> Instruction:
    """Validate a line instruction and return the parsed instruction. Assume the line is already pruned"""
    # A-instruction
    if line.startswith("@"):
        return validate_a_instruction(line, line_no)

    # Label symbol
    elif line.startswith("("):
        return validate_symdef_instruction(line, line_no)

    # C-instruction
    else:
        return validate_c_instruction(line, line_no)


def replace_predefined_symbols(instructions: list[Instruction]) -> None:
    """Replace predefined symbols by the corresponding number. Change `instructions` in-place"""
    for instruction in instructions:
        if (
            instruction.type == InstructionType.A
            and instruction.parts in PREDEFINED_SYMBOLS
        ):
            instruction.parts = PREDEFINED_SYMBOLS[instruction.parts]


def parse_label_symbols(instructions: list[Instruction]) -> dict[str, str]:
    """Parse label symbols, map them to the corresponding next instruction position. Return that symbol map. Assume predefined symbols is already replaced."""
    symbol_map: dict[str, str] = {}
    instruct_count = 0
    for instruction in instructions:
        if instruction.type == InstructionType.L:
            if instruction.parts in symbol_map:
                raise SymbolRedefinitionError(
                    f"Redefinition of the symbol {instruction.part!r} (line {instruction.line_no})"
                )
            symbol_map[instruction.parts] = str(instruct_count)
        else:
            instruct_count += 1

    return symbol_map


def replace_user_symbols(
    instructions: list[Instruction], symbol_map: dict[str, str]
) -> None:
    """Replace user symbols (variable and label) by the corresponding number. Change `instructions` in-place. Add new variable symbols to `symbol_map`"""
    address = FIRST_NOT_RESERVED_ADDRESS
    for instruction in instructions:
        if instruction.type == InstructionType.A and not instruction.parts[0].isdigit():
            if instruction.parts in symbol_map:
                instruction.parts = symbol_map[instruction.parts]
            else:
                mapped_value = str(address)
                symbol_map[instruction.parts] = mapped_value
                instruction.parts = mapped_value
                address += 1


def translate_line(instruction: Instruction) -> str:
    """Convert an instruction to its binary representation"""
    # A-instruction ( => 0vvv...vvvv)
    if instruction.type == InstructionType.A:
        value = bin(int(instruction.parts))
        value = value[2:]  # Remove '0b' at the beginning
        return pad_left(value, WORD_SIZE)

    # C-instruction ( => 111 acccccc ddd jjj)
    elif instruction.type == InstructionType.C:
        return (
            "111"
            + COMP_TABLE[instruction.parts.comp]
            + DEST_TABLE[instruction.parts.dest]
            + JUMP_TABLE[instruction.parts.jump]
        )
    # Empty string for pseudo instruction
    else:
        return ""


def validate_a_instruction(line: str, line_no: int) -> Instruction:
    """Validate a A-instruction and return the parsed instruction. Assume it is already pruned"""
    symbol = line[1:]
    if not symbol.isdigit() and not is_valid_symbol(symbol):
        raise InvalidSymbolError(
            f"Expected a non-negative integer or a valid symbol (letters, digits, '_', '.', '$', ':', not starting with a digit) after @. Got {symbol!r} (line {line_no})"
        )
    elif symbol.isdigit() and not is_valid_a_instruction_constant(symbol):
        raise InvalidAConstantError(
            f"Invalid A-instruction constant {symbol!r} (line {line_no}): "
            f"value must be between 0 and {MAX_A_CONSTANT}."
        )

    return Instruction(type=InstructionType.A, parts=symbol, line_no=line_no)


def validate_symdef_instruction(line: str, line_no: int) -> Instruction:
    """Validate symbol definition pseudo instruction and return the parsed instruction. Assume the line is already pruned"""
    symbol = line[1:-1]
    if line[-1] != ")":
        raise InvalidSymbolDefinitionError(
            f"Brackets not properly closed (line {line_no})"
        )
    if not is_valid_symbol(symbol):
        raise InvalidSymbolError(
            f"Expected a valid symbol (letters, digits, '_', '.', '$', ':', not starting with a digit). Got {symbol!r} (line {line_no})"
        )
    if symbol in PREDEFINED_SYMBOLS:
        raise InvalidSymbolError(f"Symbol {symbol!r} is re-defined (line {line_no})")

    return Instruction(type=InstructionType.L, parts=symbol, line_no=line_no)


def validate_c_instruction(line: str, line_no: int) -> Instruction:
    """Validate a C-instruction and return the parsed instruction. Assume it is already pruned"""
    parts = split_c_instruction(line)
    if not parts.comp:
        raise InvalidCInstructionError(
            f"The comp part of a C-intruction must be specified (line {line_no})"
        )
    if parts.comp not in COMP_TABLE:
        raise InvalidCInstructionError(
            f"Invalid computation encountered while parsing C-instruction (line {line_no})"
        )
    if parts.dest and parts.dest not in DEST_TABLE:
        raise InvalidCInstructionError(
            f"Invalid destination encountered while parsing C-instruction (line {line_no})"
        )
    if parts.jump and parts.jump not in JUMP_TABLE:
        raise InvalidCInstructionError(
            f"Invalid jumping encountered while parsing C-instruction (line {line_no})"
        )

    return Instruction(type=InstructionType.C, parts=parts, line_no=line_no)


def is_valid_symbol(symbol: str) -> bool:
    return bool(SYMBOL_REGEX.match(symbol))


def is_valid_a_instruction_constant(constant: str) -> bool:
    return constant.isdigit() and int(constant) <= MAX_A_CONSTANT


def split_c_instruction(line: str) -> CInstructionParts:
    """Split a C-instruction into its different parts (comp, dest, jump). Assume it is already pruned"""
    parts = line.split("=")
    dest, rest = (parts[0], parts[1]) if len(parts) == 2 else ("", parts[0])
    parts = rest.split(";")
    comp, jump = (parts[0], parts[1]) if len(parts) == 2 else (parts[0], "")
    return CInstructionParts(comp=comp, dest=dest, jump=jump)


def pad_left(string: str, size, fill: str = "0") -> str:
    """Pad a string with a specified fill character"""
    return fill * (size - len(string)) + string
