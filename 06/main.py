import argparse
import os

from assembler import assemble_file
from definitions import HACH_BIN_EXTENSION


def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("src")
    parser.add_argument("-o", "--dest")
    args = parser.parse_args()

    return args.src, args.dest or (os.path.splitext(args.src)[0] + HACH_BIN_EXTENSION)

if __name__ == "__main__":
    assemble_file(*parse_arguments())
