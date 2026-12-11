// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: Fill/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// (writes "black" in every pixel). When no key is pressed, 
// the program clears the screen (writes "white" in every pixel).

(BLACKEN)

    @SCREEN
    D=A
    @cursor
    M=D // cursor stores the address in RAM of current SCREEN position

(LOOPBLACK)
    // Check if any key is pressed
    @KBD
    D=M
    @CLEAR
    D;JEQ // jump to clear if no pressed key

    @cursor
    D=M
    @8192
    D=D-A
    @SCREEN
    D=D-A // cursor - max WHERE max = SCREEN + 32*256

    @LOOPBLACK
    D;JGE // if (cursor - max >= 0) goto LOOPBLACK

    // Blacken next 16 pixels
    @cursor
    A=M
    M=-1

    // shift cursor
    @cursor
    M=M+1

    @LOOPBLACK
    0;JMP

(CLEAR)

    @SCREEN
    D=A
    @cursor
    M=D // cursor stores the address in RAM of current SCREEN position

(LOOPWHITE)

    // Check if any key is pressed
    @KBD
    D=M
    @CONTINUE
    D;JEQ // jump to CONTINUE if no pressed key; else jump unconditionally to blacken

    @BLACKEN
    0;JMP

(CONTINUE)

    @cursor
    D=M
    @8192
    D=D-A
    @SCREEN
    D=D-A // cursor - max WHERE max = SCREEN + 32*256

    @LOOPWHITE
    D;JGE // if (cursor - max >= 0) goto LOOPBLACK

    // CLEAR next 16 pixels
    @cursor
    A=M
    M=0

    // shift cursor
    @cursor
    M=M+1

    @LOOPWHITE
    0;JMP

(END)   