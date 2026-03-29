LOAD R0 x
LOAD R1 y
loop:
ADDI R1 1
CMP R0 R1
JMP NN loop
STORE R0 ergebnis

x: WORD 10
y: WORD 1
ergebnis: WORD 0

HALT