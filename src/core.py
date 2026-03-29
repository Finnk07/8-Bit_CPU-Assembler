from src import encoder
import os 
from src import exceptions

def main(input_file, output_file):
    
    if not os.path.exists(os.path.join("input", input_file)):
        raise exceptions.AssemblerException(f"File {input_file} not found")
    
    if os.path.splitext(input_file)[1] != ".asm":
        raise exceptions.AssemblerException(f"Try using a .asm file instead of {os.path.splitext(input_file)[1]}")
    
    machine_code = encoder.encode_program(os.path.join("input", input_file))

    if machine_code == []:
        raise exceptions.AssemblerException(f"File {input_file} or Program is empty")
    
    if len(machine_code) > 255:
        raise exceptions.AssemblerException(f"Program is too long (length: {len(machine_code)})")


    hex_code = []

    for machine_code_line in machine_code:
        hex_code.append(hex(int(machine_code_line, 2))[2:])

    if os.path.exists(output_file):
        raise exceptions.AssemblerException(f"Output file {output_file} already exists")

    with open(os.path.join("output",output_file), "w") as hex_file:
        hex_file.write("v2.0 raw\n")
        for hex_line in hex_code:
            hex_file.write(hex_line+"\n" )

    print(machine_code)
    print(f"✓ Assembled successfully -> {output_file}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Assembling error:", e)