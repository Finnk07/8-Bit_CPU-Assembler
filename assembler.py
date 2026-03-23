import argparse
import core
import os

def main():
    parser = argparse.ArgumentParser(description= "8-Bit CPU Assembler")

    parser.add_argument("file", help = "assembly source file")
    parser.add_argument("-o", "--output", help= "Output file name (optional)")

    args = parser.parse_args()

    if not args.file:
        print("Usage: python assembler.py <file.asm>")
        parser.exit()

    input_file = args.file
    if args.output:
        output_file = args.output
    else:   
        output_file = args.file.split(".")[0]+".hex"

    core.main(input_file, output_file)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Assembling error:", e)