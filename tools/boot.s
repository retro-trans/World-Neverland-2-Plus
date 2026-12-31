; Appended behind the program image; entered from 8c010000 instead of the C startup.
boot:
 ldi #PACK_SRC,r4
 ldi #PACK_DST_P2,r5
 ldi #PACK_WORDS,r6
b1:
 mov.l @r4+,r0
 mov.l r0,@r5
 dt r6
 bf/s b1
 add #4,r5
 ldi #C_START,r0
 jmp @r0
 nop
 .pool
