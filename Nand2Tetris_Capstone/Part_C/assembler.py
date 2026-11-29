"""
Hack Assembler (nand2tetris Project 6)

Turns a Hack assembly program (.asm) into Hack machine code (.hack).

Usage:
    python assembler.py Prog.asm            -> writes Prog.hack
    python assembler.py Prog.asm out.hack   -> writes out.hack

How it works:
    First pass  - remove comments and blank lines, record the address of
                  every label like (LOOP).
    Second pass - turn every instruction into 16 bits. New variables get
                  RAM addresses 16, 17, 18, ...

Extra feature (K = 34, K mod 3 = 1):
    A wrong line prints a clear message with its line number,
    e.g. "Line 7: invalid instruction 'DX=A' (bad dest 'DX')",
    instead of crashing. Every error in the file is reported,
    and no .hack file is written if there are any errors.
"""

import os
import re
import sys

# ---------------------------------------------------------------- tables ---

COMP = {
    # a = 0
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    # a = 1
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

def _build_dest_table():
    """dest bits are A, D, M. The letters may come in any order
    (e.g. MD and DM both mean 011), as the official assembler allows."""
    from itertools import permutations
    table = {"": "000"}
    for bits in range(1, 8):
        letters = [c for c, b in zip("ADM", (4, 2, 1)) if bits & b]
        for p in permutations(letters):
            table["".join(p)] = format(bits, "03b")
    return table


DEST = _build_dest_table()

JUMP = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
    **{f"R{i}": i for i in range(16)},
}

# A symbol is letters, digits, _ . $ : and must not start with a digit.
SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")
MAX_A_VALUE = 32767  # 15 bits


class AsmError(Exception):
    """An error in the source program, tied to a line number."""

    def __init__(self, line_no, message):
        super().__init__(f"Line {line_no}: {message}")
        self.line_no = line_no


# ------------------------------------------------------------ first pass ---

def clean_lines(source_text):
    """Return a list of (original_line_number, instruction) with comments,
    spaces and blank lines removed."""
    result = []
    for line_no, raw in enumerate(source_text.splitlines(), start=1):
        line = raw.split("//", 1)[0]
        line = "".join(line.split())  # remove all spaces and tabs
        if line:
            result.append((line_no, line))
    return result


def first_pass(lines, errors):
    """Record the ROM address of every label. Returns (symbol_table,
    instructions, label_names). Labels are removed from the instruction list."""
    table = dict(PREDEFINED)
    labels = {}          # label name -> line number where first defined
    instructions = []
    rom_address = 0

    for line_no, line in lines:
        if line.startswith("(") or line.endswith(")"):
            if not (line.startswith("(") and line.endswith(")")):
                errors.append(AsmError(line_no, f"invalid label '{line}' (missing bracket)"))
                continue
            name = line[1:-1]
            if not SYMBOL_RE.match(name):
                errors.append(AsmError(line_no, f"invalid label name '{name}'"))
                continue
            if name in labels:
                errors.append(AsmError(
                    line_no, f"label '{name}' is already defined on line {labels[name]}"))
                continue
            if name in PREDEFINED:
                errors.append(AsmError(line_no, f"label '{name}' is a predefined symbol"))
                continue
            labels[name] = line_no
            table[name] = rom_address
        else:
            instructions.append((line_no, line))
            rom_address += 1

    return table, instructions, labels


# ----------------------------------------------------------- second pass ---

def translate_a(line_no, value, table, variables, next_var):
    """Translate @value. Returns (bits, next_var)."""
    if value == "":
        raise AsmError(line_no, "invalid instruction '@' (missing value)")

    if value.isdigit():
        number = int(value)
        if number > MAX_A_VALUE:
            raise AsmError(line_no, f"number {number} is too big (max {MAX_A_VALUE})")
        return format(number, "016b"), next_var

    if not SYMBOL_RE.match(value):
        raise AsmError(line_no, f"invalid symbol '{value}'")

    if value not in table:
        table[value] = next_var
        variables[value] = next_var
        next_var += 1
    return format(table[value], "016b"), next_var


def translate_c(line_no, line):
    """Translate dest=comp;jump into 16 bits."""
    dest, comp, jump = "", line, ""
    if "=" in comp:
        dest, comp = comp.split("=", 1)
    if ";" in comp:
        comp, jump = comp.split(";", 1)

    if "=" in line and dest == "":
        raise AsmError(line_no, f"invalid instruction '{line}' (nothing before '=')")
    if ";" in line and jump == "":
        raise AsmError(line_no, f"invalid instruction '{line}' (nothing after ';')")
    if dest not in DEST:
        raise AsmError(line_no, f"invalid instruction '{line}' (bad dest '{dest}')")
    if comp not in COMP:
        raise AsmError(line_no, f"invalid instruction '{line}' (bad comp '{comp}')")
    if jump not in JUMP:
        raise AsmError(line_no, f"invalid instruction '{line}' (bad jump '{jump}')")

    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def second_pass(instructions, table, errors):
    """Turn every instruction into 16 bits. Returns (machine_code, variables)."""
    code = []
    variables = {}
    next_var = 16

    for line_no, line in instructions:
        try:
            if line.startswith("@"):
                bits, next_var = translate_a(line_no, line[1:], table, variables, next_var)
            else:
                bits = translate_c(line_no, line)
            code.append(bits)
        except AsmError as err:
            errors.append(err)

    return code, variables


# ----------------------------------------------------------------- output ---

def assemble(asm_path, hack_path=None):
    """Assemble one file. Returns True on success, False if there were errors."""
    if hack_path is None:
        hack_path = os.path.splitext(asm_path)[0] + ".hack"

    try:
        with open(asm_path, encoding="utf-8") as f:
            source = f.read()
    except OSError as err:
        print(f"Error: cannot read '{asm_path}': {err.strerror}")
        return False

    errors = []
    lines = clean_lines(source)
    table, instructions, labels = first_pass(lines, errors)
    code, variables = second_pass(instructions, table, errors)

    if errors:
        errors.sort(key=lambda e: e.line_no)
        for e in errors:
            print(e)
        print(f"Assembly failed: {len(errors)} error(s). No .hack file written.")
        return False

    with open(hack_path, "w") as f:
        f.write("\n".join(code) + "\n" if code else "")

    print(f"OK: {asm_path} -> {hack_path} ({len(code)} instructions, "
          f"{len(labels)} labels, {len(variables)} variables)")
    return True


def main():
    if len(sys.argv) not in (2, 3):
        print("Usage: python assembler.py Prog.asm [Prog.hack]")
        sys.exit(2)
    ok = assemble(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()