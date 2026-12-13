import re
from dataclasses import dataclass
from enum import Enum

WORD_SIZE = 16
FIRST_NOT_RESERVED_ADDRESS = 16
SYMBOL_REGEX = re.compile(r"^[a-zA-Z_.$:][a-zA-Z0-9_.$:]*$")
MAX_A_CONSTANT = 2**15 - 1
HACH_BIN_EXTENSION = ".hack"

class InstructionType(Enum):
    A = "A"
    C = "B"
    L = "L" # label symbol definition

@dataclass
class CInstructionParts:
    comp: str
    dest: str 
    jump: str

@dataclass
class Instruction:
    type: InstructionType
    parts: str | CInstructionParts
    line_no: int

class InvalidSymbolError(Exception):
    pass

class InvalidCInstructionError(Exception):
    pass

class SymbolRedefinitionError(Exception):
    pass

class InvalidSymbolDefinitionError(Exception):
    pass

class InvalidAConstantError(Exception):
    pass