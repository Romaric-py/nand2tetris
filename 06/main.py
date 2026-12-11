import re

from tables import COMP_TABLE, DEST_TABLE, JUMP_TABLE, PREDEFINED_SYMBOLS

WORD_SIZE = 16


def prune_line(line: str) -> str:
    # Remove comment (starting with '//' and remove extra space)
    return re.sub(r"//.*", "", line).strip()


def prune(code: str) -> str:
    pruned_code = ""
    for line in code.split('\n'):
        pruned_line = prune_line(line)
        pruned_code += pruned_line + '\n' if pruned_line else ''
    return pruned_code.strip()

def replace_predefined_symbols(code: str) -> str:
    new_code = ""
    for line in code.split('\n'):
        if line.startswith('@'):
            new_code += ('@' + PREDEFINED_SYMBOLS.get(line[1:], line[1:]))
        else:
            new_code += line
        new_code += '\n'
    return new_code


def parse_label_symbols(code: str) -> tuple[str, dict[str, str]]:
    symbol_map: dict[str, str] = {}
    line_count = 0
    new_code = ""
    for line in code.split('\n'):
        if line.startswith('('):
            label = line[1:-1]
            symbol_map[label] = str(line_count)
        else:
            new_code += line + '\n'
            line_count += 1
    return new_code, symbol_map

def replace_user_symbols(code: str, symbol_map: dict[str, str]) -> str:
    address = 16
    new_code = ""
    for line in code.split('\n'):
        if line.startswith('@'):
            new_code += '@'
            if line[1:] in symbol_map:
                new_code += symbol_map[line[1:]]
            elif not line[1].isdigit(): # new variable symbol
                symbol = line[1:]
                symbol_map[symbol] = str(address)
                address += 1
                new_code += str(address)
            else:
                new_code += line[1:]
        else:
            new_code += line
        new_code += '\n'
    return new_code


def replace_symbols(code: str):
    # Predefined first
    code = replace_predefined_symbols(code)
    # Between brackets
    code, symbol_map = parse_label_symbols(code)
    # After each '@' , replace (label or variable) symbol
    code = replace_user_symbols(code, symbol_map)
    return code


def pad_left(string: str, size, fill: str = "0") -> str:
    return fill * (size - len(string)) + string


def translate_line(line: str) -> str:
    line = line.strip()
    # A-instruction (@v => 0vvv...vvvv)
    if line.startswith('@'):
        value = bin(int(line[1:]))[2:]  # ! possible ValueError
        return pad_left(value, WORD_SIZE)

    # C-instruction (dest=comp;jump => 111 acccccc ddd jjj)
    else:
        parts = line.split("=")
        dest, rest = (parts[0], parts[1]) if len(parts) == 2 else ("", parts[0])
        parts = rest.split(";")
        comp, jump = (parts[0], parts[1]) if len(parts) == 2 else (parts[0], "")
        return (
            "111" + COMP_TABLE[comp] + DEST_TABLE[dest] + JUMP_TABLE[jump]
        )  # ! possible KeyError


def translate(code: str):
    code = code.strip()
    lines_of_code = code.split()
    code_translated_generator = (translate_line(line) for line in lines_of_code)
    return "\n".join(code_translated_generator)


def assemble(code: str) -> str:
    pruned_code = prune(code)
    sym_replaced_code = replace_symbols(pruned_code)
    return translate(sym_replaced_code)

def assemble_file(input_file: str, output_file: str):
    with open(input_file) as src, open(output_file, 'w') as dest:
        dest.write(assemble(src.read()))

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('src_file')
    parser.add_argument('dest_file')
    args = parser.parse_args()
    assemble_file(args.src_file, args.dest_file)
