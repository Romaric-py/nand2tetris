import re
from enum import Enum
from pathlib import Path
from typing import TextIO

from asm_instructions import (
    ARITHMETIC_COMMANDS,
    INIT_COMMAND,
    OTHER_COMMANDS,
    POP_COMMANDS,
    PUSH_COMMANDS,
)


class VMCommandType(Enum):
    ARITHMETIC = 0
    PUSH = 1
    POP = 2
    LABEL = 3
    GOTO = 4
    IF = 5
    FUNCTION = 6
    RETURN = 7
    CALL = 8


class Parser:
    def __init__(self, stream: str | Path | TextIO):
        self.given_stream = stream
        if isinstance(stream, (str, Path)):
            self.stream = open(stream, "r")  # noqa: SIM115
        else:
            self.stream = stream
        self.next_command: str | None = None
        self.set_next_command()

    @staticmethod
    def prune_line(line: str) -> str:
        """Remove comment (starting with '//') and remove extra spaces"""
        return re.sub(r"//.*", "", line).strip()

    def set_next_command(self) -> None:
        """Set the next command to be processed"""
        while True:
            line = self.stream.readline()
            if not line:  # EOF
                self.next_command = None
                self._close()  # Close the stream if it was opened by this class
                return
            pruned_line = self.prune_line(line)
            if pruned_line:  # non-empty line
                self.next_command = pruned_line
                return

    def has_more_commands(self) -> bool:
        """Check if there are more commands to process"""
        return self.next_command is not None

    def advance(self) -> None:
        """Advance to the next command"""
        self.set_next_command()

    def command_type(self) -> VMCommandType:
        """Return the type of the current command"""
        if self.next_command.startswith("push"):
            return VMCommandType.PUSH
        if self.next_command.startswith("pop"):
            return VMCommandType.POP
        if self.next_command in (
            "add",
            "sub",
            "neg",
            "eq",
            "gt",
            "lt",
            "and",
            "or",
            "not",
        ):
            return VMCommandType.ARITHMETIC
        if self.next_command.startswith("label"):
            return VMCommandType.LABEL
        if self.next_command.startswith("goto"):
            return VMCommandType.GOTO
        if self.next_command.startswith("if-goto"):
            return VMCommandType.IF
        if self.next_command.startswith("function"):
            return VMCommandType.FUNCTION
        if self.next_command.startswith("return"):
            return VMCommandType.RETURN
        if self.next_command.startswith("call"):
            return VMCommandType.CALL
        raise ValueError(f"Unknown command: {self.next_command}")

    def arg1(self) -> str:
        """Return the first argument of the current command"""
        if self.command_type() == VMCommandType.ARITHMETIC:
            return self.next_command
        return self.next_command.split()[1]

    def arg2(self) -> str:
        """Return the second argument of the current command"""
        if self.command_type() not in (
            VMCommandType.PUSH,
            VMCommandType.POP,
            VMCommandType.FUNCTION,
            VMCommandType.CALL,
        ):
            raise ValueError(
                f"arg2 is not valid for command type: {self.command_type()}"
            )
        return self.next_command.split()[2]

    # Private method
    def _close(self) -> None:
        """Close the stream if it was opened by this class"""
        if isinstance(self.given_stream, (str, Path)):
            self.stream.close()


class CodeWriter:
    def __init__(self, stream: str | Path | TextIO):
        self.given_stream = stream
        if isinstance(stream, (str, Path)):
            self.stream = open(stream, "w")  # noqa: SIM115
        else:
            self.stream = stream
        self.filename = None
        self.current_function = None

    def set_filename(self, filename: str) -> None:
        """Set the current filename for static variables"""
        self.filename = filename

    def write_arithmetic(self, command: str, num: int = 0) -> None:
        """Write the assembly code for an arithmetic command"""
        asm_code = ARITHMETIC_COMMANDS[command].format(num)
        self.write(asm_code)

    def write_push_pop(self, command: VMCommandType, segment: str, index: str) -> None:
        """Write the assembly code for a push or pop command"""
        if command == VMCommandType.PUSH:
            asm_code = PUSH_COMMANDS[segment].format(index, filename=self.filename)
        elif command == VMCommandType.POP:
            asm_code = POP_COMMANDS[segment].format(index, filename=self.filename)
        else:
            raise ValueError(f"Unknown command type: {command}")
        self.write(asm_code)

    def write_init(self) -> None:
        """Write the assembly code for the VM initialization"""
        self.write(INIT_COMMAND)

    def write_label(self, label: str) -> None:
        """Write the assembly code for a label command"""
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.write(f"({full_label})")

    def write_goto(self, label: str) -> None:
        """Write the assembly code for a goto command"""
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.write(OTHER_COMMANDS["goto"].format(label=full_label))

    def write_if(self, label: str) -> None:
        """Write the assembly code for an if-goto command"""
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.write(OTHER_COMMANDS["if-goto"].format(label=full_label))

    def write_call(
        self, function_name: str, num_args: int, ret_add_counter: int
    ) -> None:
        """Write the assembly code for a call command"""
        self.write(
            OTHER_COMMANDS["call"].format(
                function_name=function_name,
                num_args=num_args,
                return_address=f"{function_name}$ret.{ret_add_counter}",
            )
        )

    def write_function(self, function_name: str, num_locals: int) -> None:
        """Write the assembly code for a function command"""
        self.current_function = function_name
        self.write(f"({function_name})")
        for _ in range(num_locals):
            self.write_push_pop(VMCommandType.PUSH, "constant", "0")

    def write_return(self) -> None:
        """Write the assembly code for a return command"""
        self.write(OTHER_COMMANDS["return"])

    def write(self, asm_code: str) -> None:
        """Write the assembly code to the output stream"""
        self.stream.write(asm_code + "\n")

    def close(self) -> None:
        """Close the stream if it was opened by this class"""
        if isinstance(self.given_stream, (str, Path)):
            self.stream.close()


class VMCodeTranslator:
    def __init__(
        self,
        input_path: str | Path,
        output_path: str | Path = "output.asm",
        bootstrap: bool = True,
    ):
        self.input_path = Path(input_path)
        self.code_writer = CodeWriter(output_path)
        self.counter = 0  # Counter for generating unique labels in assembly code
        self.bootstrap = bootstrap  # Whether to include bootstrap code

    def get_all_files(self) -> list[Path]:
        """Get all .vm files in the given path"""
        if self.input_path.is_file() and self.input_path.suffix == ".vm":
            return [self.input_path]
        elif self.input_path.is_dir():
            return list(self.input_path.glob("*.vm"))
        else:
            raise ValueError(f"Invalid path: {self.input_path}")

    def translate(self) -> str:
        """Translate all commands in the given path to assembly code"""
        if self.bootstrap:
            self.code_writer.write_init()
        for vm_file in self.get_all_files():
            self.code_writer.set_filename(vm_file.stem)
            with open(vm_file, "r") as f:
                parser = Parser(f)
                while parser.has_more_commands():
                    self._write_command(parser)
                    parser.advance()
        self.code_writer.close()

    def _write_command(self, parser: Parser) -> None:
        """Write the assembly code for the current command in the parser"""
        command_type = parser.command_type()
        if command_type == VMCommandType.ARITHMETIC:
            self.code_writer.write_arithmetic(parser.arg1(), self.counter)
            self.counter += 1
        elif command_type in (VMCommandType.PUSH, VMCommandType.POP):
            self.code_writer.write_push_pop(command_type, parser.arg1(), parser.arg2())
        elif command_type == VMCommandType.LABEL:
            self.code_writer.write_label(parser.arg1())
        elif command_type == VMCommandType.GOTO:
            self.code_writer.write_goto(parser.arg1())
        elif command_type == VMCommandType.IF:
            self.code_writer.write_if(parser.arg1())
        elif command_type == VMCommandType.FUNCTION:
            self.code_writer.write_function(parser.arg1(), int(parser.arg2()))
        elif command_type == VMCommandType.CALL:
            self.code_writer.write_call(parser.arg1(), int(parser.arg2()), self.counter)
            self.counter += 1
        elif command_type == VMCommandType.RETURN:
            self.code_writer.write_return()
        else:
            raise ValueError(f"Unknown command type: {command_type}")
