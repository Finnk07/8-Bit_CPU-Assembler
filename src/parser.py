from src import exceptions
import json

with open("isa.json") as file:
    isa = json.load(file)

registers = isa["registers"]
current_adress = 0
current_line = 0


def parse_file(filename):
    try:
        with open(filename) as file:
            lines = file.readlines()
            return parse_line(lines)
    except Exception as e:
        print("Parsing error:", e)


def parse_line(lines):
    program = []
    labels = {}

    for line in lines:
        line = line.split(";")[0]
        line = line.replace(",", "")
        line = line.strip()
        
        global current_line
        global current_adress 

        if line.find(":") != -1:
            token = line.split()
            if len(token) > 1:
                labels.update(parse_label(token[0]))
                program.append(parse_instruction(token[1:]))

                current_adress = current_adress + instruction_size(parse_instruction(token[1:])["arg"])
                current_line  = current_line +1
            else:
                labels.update(parse_label(line))
                current_line  = current_line +1
        elif line != "":
            program.append(parse_instruction(line.split()))
            
            current_adress = current_adress + instruction_size(parse_instruction(line.split())["arg"])
            current_line = current_line +1
        else:
            current_line = current_line +1 

    return {"program": program, "labels": labels}  
        

def instruction_size(arg):  
    if len(arg) <2:
        return 1
    else:
        if arg[1] not in registers:
            return 2
        else:
            return 1


def parse_label(line):
    name = line.replace(":", "")
    name = name.split()[0]
    name = name.strip()

    return {name: current_adress, name+"_line": current_line +1}


def parse_instruction(token):
    opcode = token[0]
    arguments = token[1:]

    if len(arguments) == 2 or opcode == "HALT" or opcode == "WORD":
        instruction = {
            "op": opcode,
            "arg":arguments,
            "line": current_line +1,
            "adress": current_adress
        }
    else: 
        raise exceptions.ParserException(f"{len(arguments)} Arguments given, but 2 expected", current_line)

    return instruction


if __name__ == "__main__":
    result = parse_file(input("Type in file path"))
    print(result)
    