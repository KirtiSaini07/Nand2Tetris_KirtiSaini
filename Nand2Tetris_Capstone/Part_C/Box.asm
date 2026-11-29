// Box.asm - nand2tetris Capstone, Part C (K = 34)
//
// While any key is pressed, a black box is shown on the screen.
// When the key is released, the box disappears.
//
// Box size for K = 34:
//   Top row : K = 34
//   Height  : 20 rows (rows 34 to 53)
//   Width   : 16 * ((34 mod 4) + 1) = 16 * 3 = 48 pixels from the left edge
//             = 3 screen words per row (each word is 16 pixels)
//
// Screen memory: row r starts at address SCREEN + 32*r
//   First row address = 16384 + 32*34 = 17472

(LOOP)
    // Read the keyboard: KBD is 0 when no key is pressed
    @KBD
    D=M
    @BLACK
    D;JNE           // a key is pressed -> draw black

    @color
    M=0             // no key -> color = white (0)
    @DRAW
    0;JMP

(BLACK)
    @color
    M=-1            // color = black (all 16 bits set to 1)

(DRAW)
    @17472          // address of the box's first row (row 34)
    D=A
    @addr
    M=D

    @20             // number of rows to draw
    D=A
    @rows
    M=D

(ROW)
    // Fill the 3 words (48 pixels) of the current row with color
    @color
    D=M
    @addr
    A=M
    M=D             // pixels 0-15
    A=A+1
    M=D             // pixels 16-31
    A=A+1
    M=D             // pixels 32-47

    // Move addr down one row (32 words)
    @32
    D=A
    @addr
    M=D+M

    // rows = rows - 1; repeat while rows > 0
    @rows
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP           // check the keyboard again, forever