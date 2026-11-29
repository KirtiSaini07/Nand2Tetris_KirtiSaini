# Nand2Tetris – Kirti Saini
 
This repository contains my lab work and capstone project for **Nand2Tetris**. Starting from NAND gates, I built the Hack computer step by step, wrote programs in Hack assembly, and finished with a Python assembler and a keyboard-driven box program.
 
**Full report:** [CapstoneReport_KirtiSaini.pdf](CapstoneReport_KirtiSaini.pdf)
 
---
 
## Repository structure
 
```
Nand2Tetris_KirtiSaini/
├── Project1/                 Boolean logic gates
├── Project2/                 Arithmetic chips and the ALU
├── Project3/                 Registers, RAM and the program counter
├── ASM_basics/               First Hack assembly programs
├── ASM_IO/                   Screen and keyboard programs
├── Project5/                 CPU, Memory and Computer
├── Nand2Tetris_Capstone/
│   ├── Part_A/               CPU.hdl, Memory.hdl, Computer.hdl + test screenshots
│   ├── Part_B/               assembler.py, compare.py, test programs + screenshots
│   └── Part_C/               Box.asm, Box.hack + screenshots
└── CapstoneReport_KirtiSaini.pdf
```
 
## Lab projects
 
| Folder | Contents |
| --- | --- |
| `Project1` | Not, And, Or, Xor, Mux, DMux, and their 16-bit and multi-way versions |
| `Project2` | HalfAdder, FullAdder, Add16, Inc16 and the ALU |
| `Project3` | Bit, Register, RAM8 to RAM16K, and the program counter (PC) |
| `ASM_basics` | Add, Max and Loop programs in Hack assembly |
| `ASM_IO` | Drawing on the screen and reading the keyboard |
| `Project5` | CPU, Memory and Computer chips |
 
---
 
## Capstone project
 
My individual parameter is **K = 34**. It sets the assembler's extra feature (K mod 3 = 1) and the size and position of the box in Part C.
 
### Part A – Build the computer
 
I joined my lab chips into `CPU.hdl`, `Memory.hdl` and `Computer.hdl`. All five official tests passed in the Hardware Simulator with my own chips; no built-in chips were used.
 
| Test | Steps | Outputs | Result |
| --- | --- | --- | --- |
| Memory.tst | 1,394 | 68 | ✅ Identical to compare file |
| CPU.tst | 52 | 93 | ✅ Identical to compare file |
| ComputerAdd.tst | 17 | 15 | ✅ Identical to compare file |
| ComputerMax.tst | 30 | 28 | ✅ Identical to compare file |
| ComputerRect.tst | 69 | 65 | ✅ Identical to compare file |
 
Screenshots: [`Part_A/Screenshots`](Nand2Tetris_Capstone/Part_A/Screenshots)
 
### Part B – Hack assembler in Python
 
`assembler.py` turns a Hack assembly program (`.asm`) into machine code (`.hack`) in two passes:
 
1. **First pass:** removes comments and blank lines, and records the address of every label such as `(LOOP)`.
2. **Second pass:** turns every instruction into 16 bits. New variables get RAM addresses 16, 17, 18 and so on.
The output matches the official assembler exactly for all four test programs:
 
| Program | Instructions | Result |
| --- | --- | --- |
| Add.asm | 6 | ✅ PASS |
| Max.asm | 16 | ✅ PASS |
| Rect.asm | 25 | ✅ PASS |
| Pong.asm | 27,483 | ✅ PASS |
 
**Extra feature (K mod 3 = 1): clear error messages.** For a wrong line, the assembler prints the line number and the reason instead of crashing. It reports every error in one run and writes no `.hack` file if anything is wrong.
 
```
Line 6: label 'LOOP' is already defined on line 4
Line 7: number 99999 is too big (max 32767)
Line 8: invalid instruction 'DX=A' (bad dest 'DX')
Line 9: invalid instruction 'D=Q+1' (bad comp 'Q+1')
Line 10: invalid instruction '0;JUMP' (bad jump 'JUMP')
Line 11: invalid label name '5BAD'
Assembly failed: 6 error(s). No .hack file written.
```
 
Screenshots: [`Part_B/Screenshots`](Nand2Tetris_Capstone/Part_B/Screenshots)
 
### Part C – Box program
 
While any key is held down, `Box.asm` shows a black box. When the key is released, the box disappears.
 
| Property | Calculation | Value |
| --- | --- | --- |
| Start row | K | 34 |
| Height | fixed | 20 rows (34–53) |
| Width | 16 × ((34 mod 4) + 1) | 48 pixels (3 words) |
| First screen address | 16384 + 32 × 34 | 17472 |
 
`Box.hack` was made with my own assembler from Part B, not the official one.
 
<img src="Nand2Tetris_Capstone/Part_C/Screenshots/Key_Pressed.png" alt="Box shown in the CPU Emulator while a key is pressed" width="700">
---
 
## How to run
 
You need Python 3. No extra packages are required.
 
**Assemble a program:**
 
```bash
cd Nand2Tetris_Capstone/Part_B
python assembler.py Pong.asm
```
 
**Check the output against the official file:**
 
```bash
python compare.py Pong.hack Pong.cmp.hack
```
 
**See the error messages:**
 
```bash
python assembler.py ErrorTest.asm
```
 
**Run the box program:** load `Nand2Tetris_Capstone/Part_C/Box.hack` into the CPU Emulator, set the speed to fast, click run, then hold down any key.
 
---
 
## Tools
 
- [Nand2Tetris online IDE](https://www.nand2tetris.org/software) (Hardware Simulator and CPU Emulator)
- Python 3.13
- VS Code
 
