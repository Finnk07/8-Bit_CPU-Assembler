# 8-Bit CPU Assembler

A small Python assembler for my own 8-bit CPU, which I built gate by gate in [Logisim-evolution](https://github.com/logisim-evolution/logisim-evolution).
It turns human-readable assembly (`.asm`) into a Logisim memory image (`.hex`). You load that image into the CPU's RAM and run it.

➡️ The CPU itself lives in its own repository: [Logism_8-Bit_CPU-Design](https://github.com/Finnk07/Logism_8-Bit_CPU-Design)

```
input/test.asm  ──►  assembler.py  ──►  output/test.hex  ──►  Logisim RAM  ──►  CPU runs it
```

---

## Features

- Full instruction set of the CPU: ALU ops, immediates, load/store, conditional and relative jumps, `HALT`
- **Labels** for jump targets and data (`loop:`, `x: WORD 10`)
- **`WORD`** directive to put raw data bytes into memory
- **Comments** with `;`, and optional commas between operands (`ADD R0, R1`)
- The ISA is defined in **`isa.json`**, so you can change opcodes, registers or conditions without touching the Python code
- Readable error messages with line numbers (unknown opcode, unknown register, label not found, value out of range, program too long, …)
- Output in Logisim's `v2.0 raw` format, ready for *Load Image…*

---

## Requirements

- Python 3.8+ (only the standard library is used, so there is nothing to install)

---

## Project structure

```
8-Bit_CPU-Assembler/
├── assembler.py        # Command-line entry point
├── isa.json            # Instruction set definition (opcodes, formats, registers, conditions)
├── src/
│   ├── core.py         # Drives assembly: checks files, converts to hex, writes output
│   ├── parser.py       # Pass 1: reads source, strips comments, collects labels and addresses
│   ├── encoder.py      # Pass 2: turns each instruction into binary using isa.json
│   └── exceptions.py   # ParserException, EncoderException, AssemblerException
├── input/              # Put your .asm files here
│   └── test.asm
└── output/             # Assembled .hex files appear here
    └── test.hex
```

---

## Usage

Run the assembler **from the repository root**. It reads `isa.json` relative to the current directory.

```bash
python assembler.py test.asm
```

- The source file is looked up in the **`input/`** folder, so pass only the file name.
- The result goes to the **`output/`** folder. By default it gets the same name with a `.hex` extension.

To choose your own output name:

```bash
python assembler.py test.asm -o program.hex
```

On success you will see:

```
✓ Assembled successfully -> test.hex
```

### Loading the program into the CPU

1. Open `CPU_Design.circ` in Logisim-evolution and go to the `Flat_Design` circuit.
2. Right-click the **RAM** → **Load Image…** → choose your file from `output/`.
3. Press **Reset**, then **Start**, and enable the clock (*Simulate → Auto-Tick*, `Ctrl+K`).

---

## Assembly language

### Syntax

```asm
; comment
label:                  ; a label on its own line
OPCODE  Rd, Rs          ; commas are optional
OPCODE  Rd  value
label:  OPCODE  args    ; a label in front of an instruction
name:   WORD    42      ; a data byte with a label
```

- Every instruction except `HALT` and `WORD` takes **exactly two operands**.
- Numbers are written as **decimal** values.
- Labels can be used wherever an **address** is expected (`LOAD`, `STORE`, `JMP`).

### Registers

| Name | Code |
|------|------|
| `R0` | `00` |
| `R1` | `01` |
| `R2` | `10` |
| `R3` | `11` |

### Instructions

| Instruction       | Operation                          | Bytes |
|-------------------|------------------------------------|:-----:|
| `ADD  Rd Rs`      | Rd ← Rd + Rs                       | 1 |
| `ADDI Rd imm`     | Rd ← Rd + imm                      | 2 |
| `SUB  Rd Rs`      | Rd ← Rd − Rs                       | 1 |
| `SUBI Rd imm`     | Rd ← Rd − imm                      | 2 |
| `AND  Rd Rs`      | Rd ← Rd & Rs                       | 1 |
| `ANDI Rd imm`     | Rd ← Rd & imm                      | 2 |
| `OR   Rd Rs`      | Rd ← Rd \| Rs                      | 1 |
| `ORI  Rd imm`     | Rd ← Rd \| imm                     | 2 |
| `XOR  Rd Rs`      | Rd ← Rd ^ Rs                       | 1 |
| `XORI Rd imm`     | Rd ← Rd ^ imm                      | 2 |
| `CMP  Rd Rs`      | flags ← Rd − Rs (result discarded) | 1 |
| `CMPI Rd imm`     | flags ← Rd − imm                   | 2 |
| `LOAD  Rd addr`   | Rd ← RAM[addr]                     | 2 |
| `LOADI Rd imm`    | Rd ← imm                           | 2 |
| `STORE Rs addr`   | RAM[addr] ← Rs                     | 2 |
| `JMP  cond addr`  | if cond: PC ← addr                 | 2 |
| `JMPR cond off`   | if cond: PC ← PC + off             | 2 |
| `HALT`            | stop the CPU                       | 1 |
| `WORD value`      | put a raw data byte here           | 1 |

### Jump conditions

| Condition | Meaning          | Code   |
|-----------|------------------|--------|
| *(empty)* | always           | `0000` |
| `Z`       | zero             | `0001` |
| `NZ`      | not zero         | `0010` |
| `P`       | positive         | `0011` |
| `NP`      | not positive     | `0100` |
| `N`       | negative         | `0101` |
| `NN`      | not negative     | `0110` |
| `O`       | overflow         | `0111` |
| `NO`      | no overflow      | `1000` |
| `C`       | carry            | `1001` |
| `NC`      | no carry         | `1010` |

### Machine code format

Each instruction is one 8-bit word. Instructions with an immediate, address or offset are followed by a second byte that holds that value.

```
 bit:  7 6 5 | 4 3 | 2 1 | 0
       ------+-----+-----+---
 ALU   opcode|  Rd |  Rs | 0        ADD, SUB, AND, OR, XOR, CMP
 ALU-I opcode|  Rd | 0 0 | 1  + imm ADDI, SUBI, ANDI, ORI, XORI, CMPI
 MEM   1 1 1 |  Rd | 0 0 | 0  + addr LOAD
       1 1 1 |  Rd | 0 0 | 1  + imm  LOADI
       1 1 1 |  Rs | 0 1 | 0  + addr STORE
       1 1 1 | 0 0 | 1 0 | 0         HALT  (0xE4)
 JUMP  1 1 0 |  condition  | 0  + addr JMP
       1 1 0 |  condition  | 1  + off  JMPR
```

| Opcode | Group        |
|--------|--------------|
| `000`  | ADD / ADDI   |
| `001`  | SUB / SUBI   |
| `010`  | AND / ANDI   |
| `011`  | OR / ORI     |
| `100`  | XOR / XORI   |
| `101`  | CMP / CMPI   |
| `110`  | JMP / JMPR   |
| `111`  | LOAD / LOADI / STORE / HALT |

---

## Example

`input/test.asm` counts `y` up until it equals `x`, then stores the result:

```asm
LOAD R0 x
LOAD R1 y
loop:
ADDI R1 1
CMP R0 R1
JMP NZ loop
STORE R1 ergebnis

HALT

x: WORD 10
y: WORD 1
ergebnis: WORD 0
```

Assembled to `output/test.hex`:

| Addr | Hex       | Source                 |
|-----:|-----------|------------------------|
| 0x00 | `e0 0c`   | `LOAD R0 x`            |
| 0x02 | `e8 0d`   | `LOAD R1 y`            |
| 0x04 | `09 01`   | `loop: ADDI R1 1`      |
| 0x06 | `a2`      | `CMP R0 R1`            |
| 0x07 | `c4 04`   | `JMP NZ loop`          |
| 0x09 | `ea 0e`   | `STORE R1 ergebnis`    |
| 0x0B | `e4`      | `HALT`                 |
| 0x0C | `0a`      | `x: WORD 10`           |
| 0x0D | `01`      | `y: WORD 1`            |
| 0x0E | `00`      | `ergebnis: WORD 0`     |

When the program finishes, `R1 = 10` and RAM address `0x0E` holds `10`.

---

## How it works

1. **Parser (`src/parser.py`)** reads the file line by line. It removes comments and commas, records each label with its memory address, and tracks how many bytes each instruction takes (1 or 2).
2. **Encoder (`src/encoder.py`)** looks up each mnemonic in `isa.json`. It builds the instruction byte from the opcode plus the register, condition and flag bits, and emits a second byte for immediates, addresses, offsets and resolved labels.
3. **Core (`src/core.py`)** checks that the program is between 1 and 255 bytes, converts each byte to hex, and writes the `v2.0 raw` file.

### Changing the ISA

All encodings come from `isa.json`. Each instruction has an `opcode` and a `format` list. Fields are emitted in order:

| Format entry | Meaning |
|--------------|---------|
| `"reg"`       | 2-bit register code |
| `"condition"` | 4-bit jump condition |
| `"immediate"` | 8-bit value in the following byte |
| `"adress"`    | 8-bit address or label in the following byte |
| `"relative"`  | 8-bit jump offset in the following byte |
| `"0101"` etc. | literal bits added to the instruction byte |

---

## Known limitations / roadmap

- **Negative numbers** (e.g. `LOADI R0 -5`) are not accepted yet. Write the two's-complement value instead (`251`).
- Only **decimal** literals. Hex (`0x..`) and binary (`0b..`) are planned.
- `JMPR` offsets go forward only.
- The pseudo-instructions `MUL`, `MULI`, `DIV`, `DIVI` and `MOV` are listed in `isa.json` but **not implemented yet**.
- The assembler must be run from the repository root, and input/output always use the `input/` and `output/` folders.
- An existing file in `output/` with the same name is overwritten.
