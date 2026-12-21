# PUSH commands
_PUSH_D_TO_STACK = """
    @SP 
    A=M
    M=D
    @SP
    AM=M+1
"""

PUSH_CONSTANT_COMMAND = (
    """
    @{0}
    D=A
"""
    + _PUSH_D_TO_STACK
)

_PUSH_SEG_COMMAND = (
    """
    @{{0}}
    D=A
    @{seg}
    A=D+M
    D=M
"""
    + _PUSH_D_TO_STACK
)


PUSH_LOCAL_COMMAND = _PUSH_SEG_COMMAND.format(seg="LCL")

PUSH_ARGUMENT_COMMAND = _PUSH_SEG_COMMAND.format(seg="ARG")

PUSH_THIS_COMMAND = _PUSH_SEG_COMMAND.format(seg="THIS")

PUSH_THAT_COMMAND = _PUSH_SEG_COMMAND.format(seg="THAT")

PUSH_TEMP_COMMAND = (
    """
    @{0}
    D=A
    @5
    A=D+A
    D=M
"""
    + _PUSH_D_TO_STACK
)

PUSH_POINTER_COMMAND = (
    """
    @{0}
    D=A
    @THIS
    A=D+A
    D=M
"""
    + _PUSH_D_TO_STACK
)

PUSH_STATIC_COMMAND = (
    """
    @{filename}.{0}
    D=M
"""
    + _PUSH_D_TO_STACK
)


PUSH_COMMANDS = {
    "constant": PUSH_CONSTANT_COMMAND,
    "local": PUSH_LOCAL_COMMAND,
    "argument": PUSH_ARGUMENT_COMMAND,
    "this": PUSH_THIS_COMMAND,
    "that": PUSH_THAT_COMMAND,
    "temp": PUSH_TEMP_COMMAND,
    "pointer": PUSH_POINTER_COMMAND,
    "static": PUSH_STATIC_COMMAND,
}

# POP commands
_WRITE_INTO_SEG = """
    @R13
    M=D
    @SP
    AM=M-1
    D=M
    @R13
    A=M
    M=D
"""

_POP_SEG_COMMAND = (
    """
    @{seg}
    D=M
    @{{0}}
    D=D+A
"""
    + _WRITE_INTO_SEG
)

POP_LOCAL_COMMAND = _POP_SEG_COMMAND.format(seg="LCL")
POP_ARGUMENT_COMMAND = _POP_SEG_COMMAND.format(seg="ARG")
POP_THIS_COMMAND = _POP_SEG_COMMAND.format(seg="THIS")
POP_THAT_COMMAND = _POP_SEG_COMMAND.format(seg="THAT")

POP_TEMP_COMMAND = (
    """
    @5
    D=A
    @{0}
    D=D+A
"""
    + _WRITE_INTO_SEG
)

POP_POINTER_COMMAND = (
    """
    @THIS
    D=A
    @{0}
    D=D+A
"""
    + _WRITE_INTO_SEG
)

POP_STATIC_COMMAND = (
    """
    @{filename}.{0}
    D=A
"""
    + _WRITE_INTO_SEG
)

POP_COMMANDS = {
    "local": POP_LOCAL_COMMAND,
    "argument": POP_ARGUMENT_COMMAND,
    "this": POP_THIS_COMMAND,
    "that": POP_THAT_COMMAND,
    "temp": POP_TEMP_COMMAND,
    "pointer": POP_POINTER_COMMAND,
    "static": POP_STATIC_COMMAND,
}

# ARITHMETIC commands

_BIN_COMMAND = """
    @SP
    AM=M-1
    D=M
    A=A-1
    M={0}
"""
_UN_COMMAND = """
    @SP
    A=M-1
    M={0}
"""

_COMP_COMMAND = """
    @SP
    AM=M-1
    D=M
    A=A-1
    D=M-D
    M=0
    @END_{{0}}
    D;{jump}
    @SP
    A=M-1
    M=-1
(END_{{0}})
"""

ADD_COMMAND = _BIN_COMMAND.format("D+M")

SUB_COMMAND = _BIN_COMMAND.format("M-D")

NEG_COMMAND = _UN_COMMAND.format("-M")

EQ_COMMAND = _COMP_COMMAND.format(jump="JNE")

GT_COMMAND = _COMP_COMMAND.format(jump="JLE")

LT_COMMAND = _COMP_COMMAND.format(jump="JGE")

AND_COMMAND = _BIN_COMMAND.format("D&M")

OR_COMMAND = _BIN_COMMAND.format("D|M")

NOT_COMMAND = _UN_COMMAND.format("!M")

ARITHMETIC_COMMANDS = {
    "add": ADD_COMMAND,
    "sub": SUB_COMMAND,
    "neg": NEG_COMMAND,
    "eq": EQ_COMMAND,
    "gt": GT_COMMAND,
    "lt": LT_COMMAND,
    "and": AND_COMMAND,
    "or": OR_COMMAND,
    "not": NOT_COMMAND,
}

# -- VALID TIL HERE -- #


# Goto command
GOTO_COMMAND = """
    @{label}
    0;JMP
"""

IF_COMMAND = """
    @SP
    AM=M-1
    D=M
    @{label}
    D;JNE
"""


CALL_COMMAND = f"""
    @{{return_address}}
    D=A
    {_PUSH_D_TO_STACK}

    @LCL
    D=M
    {_PUSH_D_TO_STACK}

    @ARG
    D=M
    {_PUSH_D_TO_STACK}

    @THIS
    D=M
    {_PUSH_D_TO_STACK}

    @THAT
    D=M
    {_PUSH_D_TO_STACK}

    @SP
    D=M
    @5
    D=D-A
    @{{num_args}}
    D=D-A
    @ARG
    M=D

    @SP
    D=M
    @LCL
    M=D

    @{{function_name}}
    0;JMP
({{return_address}})
"""

_RESTORE_FRAME = """
    @R13
    AM=M-1
    D=M
    @{0}
    M=D
"""

RETURN_COMMAND = f"""
    @LCL
    D=M
    @R13
    M=D

    @5
    A=D-A
    D=M
    @R14
    M=D

    @SP
    AM=M-1
    D=M
    @ARG
    A=M
    M=D

    @ARG
    D=M+1
    @SP
    M=D

    {_RESTORE_FRAME.format("THAT")}
    {_RESTORE_FRAME.format("THIS")}
    {_RESTORE_FRAME.format("ARG")}
    {_RESTORE_FRAME.format("LCL")}

    @R14
    A=M
    0;JMP
"""

# VM initialization command
INIT_COMMAND = f"""
    @256
    D=A
    @SP
    M=D
    // call Sys.init 0
    {CALL_COMMAND.format(function_name="Sys.init", num_args=0, return_address="Sys.init$ret.0")}
"""


OTHER_COMMANDS = {
    "goto": GOTO_COMMAND,
    "if-goto": IF_COMMAND,
    # function can be handled here because it needs to repeat (not just replace a placeholder)
    "call": CALL_COMMAND,
    "return": RETURN_COMMAND,
}
