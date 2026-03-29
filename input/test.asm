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

