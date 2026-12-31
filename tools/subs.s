; Movie subtitles.  The player hands each decoded frame (320x240, 4:2:0 macroblocks) to the YUV converter by DMA.
; The frame itself may be a reference for later frames, so it is never changed: the last three macroblock rows are
; sent separately from a copy (in the unused tail of the same frame buffer) with the text drawn into it.

; in place of mwExecVsync in both movie loops.  r11 = player, r12 = file name
h_movie:
 mov.l r14,@-r15
 mov.l r13,@-r15
 mov.l r10,@-r15
 mov.l r9,@-r15
 mov.l r8,@-r15
 sts.l pr,@-r15
 add #-8,r15
 ldi #MWVSYNC,r0
 jsr @r0
 nop
 mov.l @r11,r1
 mov.l @(36,r1),r0      ; GetTime(player,&count,&unit)
 mov r11,r4
 mov r15,r5
 mov r15,r6
 jsr @r0
 add #4,r6
 mov.l @r15,r8
 mov.l @(4,r15),r9
 mov #100,r0
 mul.l r0,r8
 sts macl,r8            ; count*100 is compared with hundredths*unit, no division needed
 ldi #CUES,r10
 mov.b @r12,r0
 cmp/eq #0x6f,r0        ; o(pen01/open02)
 bf mv1
 mov.b @(5,r12),r0
 cmp/eq #0x31,r0
 bt mv2
 bra mv2
 add #4,r10
mv1:
 cmp/eq #0x65,r0        ; e(nd01)
 bf mv0
 add #8,r10
mv2:
 mov.l @r10,r10
mv3:
 mov.w @r10+,r1
 extu.w r1,r1
 mov.w @r10+,r2
 extu.w r2,r2
 mov.l @r10+,r13
 tst r13,r13
 bt mv4
 mul.l r9,r1
 sts macl,r1
 cmp/hs r1,r8
 bf mv0
 mul.l r9,r2
 sts macl,r2
 cmp/hs r2,r8
 bt mv3
 bra mv4
 nop
mv0:
 mov #0,r13
mv4:
 ldi #SUB_CUR,r14
 mov.l @r14,r0
 cmp/eq r13,r0
 bt mv9
 mov #0,r0
 mov.l r0,@r14
 tst r13,r13
 bt mv9
 bsr drawcue
 mov r13,r4
 mov.l r13,@r14
mv9:
 add #8,r15
 lds.l @r15+,pr
 mov.l @r15+,r8
 mov.l @r15+,r9
 mov.l @r15+,r10
 mov.l @r15+,r13
 rts
 mov.l @r15+,r14
 .pool

; r4 = cue: { byte x, byte y, text, 10 = next line or 0 = end }.  Fills SUB_MAP: 0 clear, 16 outline, 235 letter
drawcue:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov r4,r8
 ldi #SUB_MAPEND,r1
 ldi #SUB_LONGS,r2
 mov #0,r0
dc0:
 dt r2
 bf/s dc0
 mov.l r0,@-r1
dc1:
 mov.b @r8+,r1
 extu.b r1,r1
 mov.b @r8+,r2
 extu.b r2,r2
 mov r2,r3
 shll8 r3
 shll2 r2
 shll2 r2
 shll2 r2
 add r2,r3
 ldi #SUB_MAP,r9
 add r3,r9
 add r1,r9
dc2:
 mov.b @r8+,r0
 tst r0,r0
 bt dcx
 cmp/eq #10,r0
 bt dc1
 add #-32,r0
 shll2 r0
 shll2 r0
 shll r0
 ldi #SUB_FONT,r10
 add r0,r10
 mov.w @r10+,r7
 mov #12,r6
 mov r9,r5
dc3:
 mov.w @r10+,r4
 shll16 r4
 mov r5,r3
dc4:
 tst r4,r4
 bt dc6
 shll r4
 bf dc5
 mov r3,r1
 ldi #0xfffffebf,r0
 add r0,r1
 mov #3,r11
dc7:
 mov #3,r12
dc8:
 mov.b @r1,r0
 cmp/eq #-21,r0
 bt dc9
 mov #16,r0
 mov.b r0,@r1
dc9:
 dt r12
 bf/s dc8
 add #1,r1
 ldi #317,r0
 dt r11
 bf/s dc7
 add r0,r1
 mov #-21,r0
 mov.b r0,@r3
dc5:
 bra dc4
 add #1,r3
dc6:
 ldi #320,r0
 dt r6
 bf/s dc3
 add r0,r5
 bra dc2
 add r7,r9
dcx:
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; in place of the DMA request: r4 = converter, r5 = frame, r6 = bytes, r7 = mode, @r15 = where the request handle goes
h_yuv:
 ldi #SUB_CUR,r0
 mov.l @r0,r0
 tst r0,r0
 bt hy0
 ldi #0x1c200,r0
 cmp/eq r0,r6
 bt hy1
hy0:
 ldi #YUVSEND,r0
 jmp @r0
 nop
hy1:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov.l r13,@-r15
 mov.l r14,@-r15
 sts.l pr,@-r15
 mov.l @(32,r15),r8
 mov r5,r9
 mov r7,r10
 mov r4,r14
 ldi #0x5a00,r0
 sub r0,r6
 mov.l r8,@-r15
 ldi #YUVSEND,r0
 jsr @r0
 nop
 add #4,r15
 tst r0,r0
 bt hy2
 bra hyx                ; queue full: the caller tries again
 nop
hy2:
 ldi #0x16800,r1
 add r9,r1
 ldi #0x20000,r12
 add r9,r12
 mov r12,r2
 ldi #0x5a0,r3
hy3:
 mov.l @r1+,r0
 mov.l r0,@r2
 mov.l @r1+,r0
 mov.l r0,@(4,r2)
 mov.l @r1+,r0
 mov.l r0,@(8,r2)
 mov.l @r1+,r0
 mov.l r0,@(12,r2)
 dt r3
 bf/s hy3
 add #16,r2
 ldi #SUB_MAP,r11
 ldi #384,r13
 mov #SUB_TOP,r5
hy4:
 mov r5,r1              ; r1 = luma of this row, r2 = chroma
 shlr2 r1
 shlr2 r1
 ldi #7680,r0
 mul.l r0,r1
 sts macl,r1
 add r12,r1
 mov r1,r2
 mov r5,r0
 and #14,r0
 shll2 r0
 add r0,r2
 mov r5,r0
 and #8,r0
 shll2 r0
 shll2 r0
 add r0,r1
 mov r5,r0
 and #7,r0
 shll2 r0
 shll r0
 add r0,r1
 add #64,r1
 add #64,r1
 mov #20,r9
hy5:
 mov.l @r11,r0
 mov.l @(4,r11),r3
 or r3,r0
 mov.l @(8,r11),r3
 or r3,r0
 mov.l @(12,r11),r3
 or r3,r0
 tst r0,r0
 bt hy7
 mov.l @r11,r0
 mov r1,r3
 bsr putl
 mov r2,r4
 mov.l @(4,r11),r0
 mov r1,r3
 add #4,r3
 mov r2,r4
 bsr putl
 add #2,r4
 mov.l @(8,r11),r0
 mov r1,r3
 add #64,r3
 mov r2,r4
 bsr putl
 add #4,r4
 mov.l @(12,r11),r0
 mov r1,r3
 add #68,r3
 mov r2,r4
 bsr putl
 add #6,r4
hy7:
 add #16,r11
 add r13,r1
 dt r9
 bf/s hy5
 add r13,r2
 add #1,r5
 mov #SUB_BOT,r0
 cmp/eq r0,r5
 bf hy4
 mov.l @r8,r4
 mov.l @r4,r4
 ldi #YUVWAIT,r0
 jsr @r0
 nop
hy8:
 mov r14,r4
 mov r12,r5
 ldi #0x5a00,r6
 mov r10,r7
 mov.l r8,@-r15
 ldi #YUVSEND,r0
 jsr @r0
 nop
 add #4,r15
 ldi #0x100,r1
 cmp/eq r1,r0
 bt hy8
hyx:
 lds.l @r15+,pr
 mov.l @r15+,r14
 mov.l @r15+,r13
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8

; four pixels: r0 = map bytes, r3 = luma, r4 = chroma
putl:
 tst r0,r0
 bt pl9
 mov #4,r6
pl1:
 tst #255,r0
 bt pl2
 mov.b r0,@r3
pl2:
 shlr8 r0
 dt r6
 bf/s pl1
 add #1,r3
 ldi #0x8080,r7
 mov.w r7,@r4
 add #64,r4
 mov.w r7,@r4
pl9:
 rts
 nop
 .pool
