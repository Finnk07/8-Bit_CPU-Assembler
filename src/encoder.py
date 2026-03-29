from src import parser
import json
from src import exceptions


with open("isa.json") as file:
    isa = json.load(file)

instructions = isa["instructions"]
registers = isa["registers"]
conditions = isa["conditions"]


def encode_program(file):
    global labels 
    result = parser.parse_file(file)
    program = result["program"]
    labels = result["labels"]
    machine_code = []

    try:
        for inst in program:
            encoded_inst = encode_instruction(inst)
            inst_bin = encoded_inst["i_bin"]
            following_bin = encoded_inst["following"]
        
            if inst_bin != "":
                machine_code.append(inst_bin)
            if following_bin != "":
                machine_code.append(following_bin)        
    except Exception as e:
        print("Encoding error:", e)

    return machine_code


def encode_instruction(inst):
    line = inst["line"]
    op = inst["op"]

    if op in instructions:
        opcode = instructions[op]["opcode"]
    else:
        raise exceptions.EncoderException(f"Opcode {op} not defined", line)

    format = instructions[op]["format"]
    
    inst_bin = opcode
    following_bin = ""
    iteration_variable = 0

    for arg in format:
        if arg == "reg":
            inst_bin = inst_bin + encode_register(inst["arg"][iteration_variable], line)
        elif arg == "adress":
            if inst["arg"][iteration_variable].isdigit():
                following_bin = following_bin + encode_adress(inst["arg"][iteration_variable], line)
            else:
                following_bin = following_bin + resolve_label(inst["arg"][iteration_variable], line)
        elif arg == "condition":
            inst_bin = inst_bin + encode_condition(inst["arg"][iteration_variable], line)
        elif arg == "relative":
            following_bin = following_bin + encode_relative(inst["arg"][iteration_variable], line, inst["adress"])
        elif arg == "immediate":
            following_bin = following_bin + encode_immediate(inst["arg"][iteration_variable], line)
        elif arg.isdigit():
            inst_bin = inst_bin + arg
        
        iteration_variable = iteration_variable +1 

    return {"i_bin": inst_bin, "following": following_bin}


def encode_register(reg, line):
    if not reg.isdigit():
        if reg in registers:
            return registers[reg]
        else:
            raise exceptions.EncoderException(f"Register {reg} not defined", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (int {reg} instead of str register)", line)


def encode_condition(condition, line):
    if not condition.isdigit():
        if condition in conditions:
            return conditions[condition]
        else:
            raise exceptions.EncoderException(f"Condition {condition} not defined", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (int {condition} instead of str condition)", line)
    

def encode_immediate(immediate, line):
    if immediate.isdigit():
        if -128 <= int(immediate) <= 127:
            return bin(int(immediate))[2:].zfill(8)
        else:
            raise exceptions.EncoderException(f"Immediate {immediate} out of range", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (str {immediate} instead of int immediate)", line)
    

def encode_relative(relative, line, current_adress):
    if relative.isdigit():
        if int(relative) + int(current_adress) <= 255:
            return bin(int(relative))[2:].zfill(8)
        else:
            raise exceptions.EncoderException(f"Relative Jump +{relative} out of range", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (str {relative} instead of int relative)", line)
    

def encode_adress(adress, line):
    if adress.isdigit():
        if int(adress) <= 255:
            return bin(int(adress))[2:].zfill(8)
        else:
            raise exceptions.EncoderException(f"Adress {adress} out of range", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (str {adress} instead of int adress)", line)
    

def resolve_label(label, line):
    if not label.isdigit():
        if label in labels:
            return bin(int(labels[label]))[2:].zfill(8)
        else:
            raise exceptions.EncoderException(f"Label {label} not found", line)
    else: 
        raise exceptions.EncoderException(f"Wrong argument given (int {label} instead of str label)", line)


if __name__ == "__main__":
    print(encode_program("input/test.asm"))