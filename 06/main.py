import argparse

from assembler import assemble_file

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("src_file")
    parser.add_argument("dest_file")
    args = parser.parse_args()
    assemble_file(args.src_file, args.dest_file)
