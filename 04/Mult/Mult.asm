// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: Mult/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)

    @2
    M=0

    @1
    D=M // R1
    @i
    M=D // i = R1

(LOOP)
    @i
    D=M  // load i into D
    @END
    D;JLE // if i <= 0 goto END

    // R2 = R2 + R0
    @0
    D=M
    @2
    M=D+M

    // i--
    @i
    M=M-1

    @LOOP
    0;JMP // goto LOOP
(END)
@END
0;JMP
