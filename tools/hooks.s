; Runtime text hooks.  r0-r3 scratch, r4-r7 args, r8-r14 callee saved (Hitachi ABI).
; Redirect token: byte 0x11-0x1e, then two bytes |0x80 -> PACK + index*4  (NUL-free, survives plain copies)

; tr: r5 -> r5 (resolved).  Clobbers r1,r2 only.
tr5:
 mov.b @r5,r1
 mov #0x11,r2
 extu.b r1,r1
 cmp/hs r2,r1
 bf tr5x
 mov #0x1e,r2
 cmp/hi r2,r1
 bt tr5x
 add #-0x11,r1
 shll8 r1
 shlr r1
 add #1,r5
 mov.b @r5+,r2
 shll8 r1
 shlr r1
 add #0,r1
 mov.l r3,@-r15
 mov #127,r3
 and r3,r2
 shll8 r2
 shlr r2
 add r2,r1
 mov.b @r5,r2
 and r3,r2
 add r2,r1
 mov.l @r15+,r3
 shll2 r1
 ldi #PACK,r5
 add r1,r5
tr5x:
 rts
 nop
 .pool

; void strcpy(r4 dst, r5 src) : r0 preserved
h_strcpy:              ; the compiler relies on this routine changing only r2,r4,r5
 mov.l r1,@-r15
 sts.l pr,@-r15
 bsr tr5
 nop
sc1:
 mov.b @r5+,r2
 mov.b r2,@r4
 tst r2,r2
 bf/s sc1
 add #1,r4
 lds.l @r15+,pr
 rts
 mov.l @r15+,r1

; char *strcat(r4 dst, r5 src)
h_strcat:              ; may change only r0,r2,r6,r7
 mov.l r1,@-r15
 mov.l r5,@-r15
 sts.l pr,@-r15
 bsr tr5
 mov r4,r6
sa0:
 mov.b @r6,r2
 tst r2,r2
 bt sa1
 bra sa0
 add #1,r6
sa1:
 mov.b @r5,r0         ; 0x0e = English ordinal ending for the number just written
 cmp/eq #14,r0
 bf sa5
 add #1,r5
 mov r6,r1
 add #-1,r1
 mov.b @r1,r2         ; last digit
 add #-1,r1
 cmp/hs r4,r1
 bf sa2
 mov.b @r1,r0
 cmp/eq #49,r0        ; 10-19: always th
 bt sa3
sa2:
 mov r2,r0
 mov #115,r1          ; s
 mov #116,r7          ; t
 cmp/eq #49,r0
 bt sa4
 mov #110,r1          ; n
 mov #100,r7          ; d
 cmp/eq #50,r0
 bt sa4
 mov #114,r1          ; r
 cmp/eq #51,r0
 bt sa4
sa3:
 mov #116,r1          ; t
 mov #104,r7          ; h
sa4:
 mov.b r1,@r6
 add #1,r6
 mov.b r7,@r6
 add #1,r6
sa5:
 mov.b @r5+,r2
 mov.b r2,@r6
 tst r2,r2
 bf/s sa5
 add #1,r6
 mov r4,r0
 lds.l @r15+,pr
 mov.l @r15+,r5
 rts
 mov.l @r15+,r1

; macro engine copy: returns pointer to end (no terminator written)
h_cpyend:
 sts.l pr,@-r15
 bsr tr5
 nop
ce1:
 mov.b @r5+,r2
 tst r2,r2
 bt ce2
 mov.b r2,@r4
 bra ce1
 add #1,r4
ce2:
 lds.l @r15+,pr
 rts
 mov r4,r0

; int sprintf(r4 buf, [sp] fmt, [sp+4] args...)   format may start with 0x1f <order digits> 0x1f
h_sprintf:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 sts.l pr,@-r15
 mov r15,r8
 add #20,r8          ; r8 -> caller stack args
 add #-128,r15       ; local: 16 in-args at 0, 16 out-args at 64
 mov r4,r9
 mov.l @r8+,r5
 bsr tr5
 nop
 mov r5,r10
 mov r15,r1
 mov #16,r2
sp1:
 mov.l @r8+,r3
 mov.l r3,@r1
 dt r2
 bf/s sp1
 add #4,r1
 ; order prefix?
 mov r15,r11
 add #64,r11          ; r11 -> out args
 mov.b @r10,r0
 cmp/eq #0x1f,r0
 bt/s sp3
 mov #0,r2
sp2:                  ; identity copy
 mov r2,r0
 mov.l @(r0,r15),r1
 mov.l r1,@(r0,r11)
 add #4,r2
 mov #64,r0
 cmp/hs r0,r2
 bf sp2
 bra sp5
 nop
sp3:
 add #1,r10
 mov r11,r3
sp4:
 mov.b @r10+,r0
 cmp/eq #0x1f,r0
 bt sp5
 add #-49,r0
 shll2 r0
 mov.l @(r0,r15),r1
 mov.l r1,@r3
 bra sp4
 add #4,r3
sp5:                  ; resolve every %s argument
 mov r10,r6
 mov r11,r7
sp6:
 mov.b @r6+,r0
 tst r0,r0
 bt sp9
 cmp/eq #37,r0
 bf sp6
sp7:
 mov.b @r6+,r0
 cmp/eq #37,r0
 bt sp6
 cmp/eq #115,r0
 bt sp8
 mov #65,r1
 cmp/ge r1,r0
 bf sp7               ; flags / width digits
 cmp/eq #108,r0
 bt sp7
 bra sp6
 add #4,r7
sp8:
 mov.l @r7,r5
 bsr tr5
 nop
 mov.l r5,@r7
 bra sp6
 add #4,r7
sp9:
 mov r9,r6
 mov r10,r7
 mov #0,r5
 mov.l r11,@-r15
 ldi #VPRINTF,r3
 jsr @r3
 mov #1,r4
 add #4,r15
 ; an empty argument can leave "Jima Shorg : Shokri" -> drop the space before a colon
 mov r9,r1            ; read
 mov r9,r2            ; write
pc1:
 mov.b @r1+,r4
 tst r4,r4
 bt pc9
 mov #58,r5
 cmp/eq r5,r4
 bf pc2
 cmp/hi r9,r2
 bf pc2
 mov r2,r6
 add #-1,r6
 mov.b @r6,r6
 mov #32,r5
 cmp/eq r5,r6
 bf pc2
 add #-1,r2
 add #-1,r0           ; length returned
pc2:
 mov.b r4,@r2
 bra pc1
 add #1,r2
pc9:
 mov.b r4,@r2
 add #127,r15
 add #1,r15
 lds.l @r15+,pr
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; int glyph(r4 str) : r0 glyph id (or -1 newline, -100..-91 colour), r1 bytes consumed
h_glyph:
 mov.b @r4,r2
 mov #1,r1
 extu.b r2,r3
 mov #38,r0
 cmp/eq r0,r3
 bt gl_amp
 mov.b @r4,r0
 cmp/pz r0
 bf gl_dbl
gl_asc:
 mov r3,r0
 add r0,r0
 ldi #ASCII_MAP,r3
 mov.w @(r0,r3),r0
 rts
 extu.w r0,r0
gl_amp:
 mov.b @(1,r4),r0
 cmp/eq #97,r0
 bt gl_nl
 add #-48,r0
 mov #9,r2
 cmp/hi r2,r0
 bt gl_asc
 mov #2,r1
 rts
 add #-100,r0
gl_nl:
 mov #2,r1
 rts
 mov #-1,r0
gl_dbl:
 mov.b @(1,r4),r0
 mov #2,r1
 mov.l r5,@-r15
 mov.l r6,@-r15
 mov.l r7,@-r15
 ldi #CHARSET,r5
 mov r0,r7
 mov #0,r6
gl1:
 mov.b @r5+,r0
 tst r0,r0
 bt gl_none
 cmp/eq r0,r2
 bf/s gl2
 mov.b @r5+,r0
 cmp/eq r0,r7
 bt gl3
gl2:
 bra gl1
 add #1,r6
gl_none:
 mov #0,r6
gl3:
 mov r6,r0
 mov.l @r15+,r7
 mov.l @r15+,r6
 rts
 mov.l @r15+,r5
 .pool

; void drawstr(r4 x, r5 y, r6 str)
h_draw:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 sts.l pr,@-r15
 mov r4,r8            ; x
 mov r4,r9            ; left
 mov r5,r10           ; y
 mov r6,r5
 bsr tr5
 nop
 mov r5,r11
dr1:
 mov.b @r11,r0
 tst r0,r0
 bt dr9
 bsr h_glyph
 mov r11,r4
 add r1,r11
 mov r0,r6
 mov r8,r4
 ldi #DRAWGLYPH,r0
 jsr @r0
 mov r10,r5
 cmp/pz r0
 bt dr2
 mov r9,r8
 bra dr1
 add #14,r10
dr2:
 bra dr1
 add r0,r8
dr9:
 lds.l @r15+,pr
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; int textw(r4 str) : width of the string in units of 6 px (what strlen() meant for 12 px text)
h_textw:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 sts.l pr,@-r15
 mov r4,r5
 bsr tr5
 mov #0,r8            ; current width
 mov r5,r10
 mov #0,r9            ; max
tw1:
 mov.b @r10,r0
 tst r0,r0
 bt tw9
 bsr h_glyph
 mov r10,r4
 add r1,r10
 mov r0,r4
 ldi #GLYPHW,r0
 jsr @r0
 nop
 cmp/pz r0
 bt tw2
 cmp/gt r9,r8
 bf tw3
 mov r8,r9
tw3:
 bra tw1
 mov #0,r8
tw2:
 bra tw1
 add r0,r8
tw9:
 cmp/gt r9,r8
 bf tw4
 mov r8,r9
tw4:
 mov r9,r0            ; (w+3)/6  = ((w+3)*10923)>>16
 add #3,r0
 ldi #10923,r1
 mul.l r1,r0
 sts macl,r0
 shlr16 r0
 lds.l @r15+,pr
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; int platew(r4 text) : length for the name plates, 2 x (letters of 12 px that cover the text), colour code counted as before
h_platew:
 mov.l r4,@-r15
 sts.l pr,@-r15
 bsr h_textw          ; r0 = width / 6
 nop
 lds.l @r15+,pr
 mov.l @r15+,r4
 add #1,r0
 shlr r0
 mov.b @r4,r1
 mov #38,r2
 cmp/eq r2,r1
 bf pw1
 add #1,r0
pw1:
 rts
 shll r0

; void append(r4 box, r5 str) : add glyphs, then word wrap the whole box
h_append:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 sts.l pr,@-r15
 mov r4,r8
 bsr tr5
 nop
 mov r5,r9
 mov.w @(10,r8),r0
 extu.w r0,r10        ; count
ap1:
 mov.b @r9,r0
 tst r0,r0
 bt ap9
 ldi #512,r1
 cmp/hs r1,r10
 bt ap9
 bsr h_glyph
 mov r9,r4
 add r1,r9
 mov r0,r2
 mov r10,r0
 add r0,r0
 mov r8,r1
 add #12,r1
 mov.w r2,@(r0,r1)
 bra ap1
 add #1,r10
ap9:
 mov r10,r0
 mov.w r0,@(10,r8)
 mov r8,r4
 bsr wrap
 mov #0,r5
 lds.l @r15+,pr
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; wrap(r4 box, r5 room) -> r0 number of lines.  Replaces spaces by newlines where a word would not fit.
; room = width to keep free after the last glyph (for the page marker of a growing box), or 0
wrap:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov.l r13,@-r15
 mov.l r14,@-r15
 sts.l pr,@-r15
 mov r4,r8
 mov.w @(10,r8),r0
 extu.w r0,r9         ; glyphs left
 mov.w @(4,r8),r0
 exts.w r0,r10        ; box width
 mov r8,r11
 add #12,r11          ; cursor
 mov #0,r12           ; x
 mov #0,r13           ; address of last space
 mov #1,r14           ; lines
 mov.l r5,@-r15       ; room after the last glyph
 mov.l r13,@-r15      ; width since last space
wr1:
 tst r9,r9
 bt wr9
 add #-1,r9
 mov.w @r11+,r4
 mov r4,r0
 cmp/eq #-1,r0
 bf wr2
 mov #0,r12
 mov #0,r13
 bra wr1
 add #1,r14
wr2:
 mov.l r4,@-r15
 ldi #GLYPHW,r0
 jsr @r0
 nop
 mov.l @r15+,r4
 add r0,r12
 ldi #SPACE_GLYPH,r1
 cmp/eq r1,r4
 bf wr3
 mov r11,r13
 add #-2,r13
 mov #0,r1
 bra wr4
 mov.l r1,@r15
wr3:
 mov.l @r15,r1
 add r0,r1
 mov.l r1,@r15
wr4:
 cmp/gt r10,r12
 bt wr6
 cmp/eq r10,r12       ; the renderer breaks by itself once a line is exactly full: a newline after that would leave
 bf wr1               ; an empty line and push the end of the text out of the box
 tst r9,r9
 bt wr1
wr6:
 tst r13,r13
 bt wr5
 mov #-1,r1
 mov.w r1,@r13
 mov #0,r13
 mov.l @r15,r12
 bra wr1
 add #1,r14
wr5:                  ; no space on this line: the renderer breaks at the glyph
 mov r0,r12
 bra wr1
 add #1,r14
wr9:
 mov.l @(4,r15),r0
 tst r0,r0
 bt wr10
 add r0,r12
 cmp/gt r10,r12
 bf wr10
 add #1,r14           ; no room for the marker: the last word goes down with it
 tst r13,r13
 bt wr10
 mov #-1,r1
 mov.w r1,@r13
wr10:
 add #8,r15
 mov r14,r0
 lds.l @r15+,pr
 mov.l @r15+,r14
 mov.l @r15+,r13
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; box *msgbox(r4 x, r5 y, r6 str) : 168 px wide, height grows with the text
h_msgbox:
 mov.l r8,@-r15
 mov.l r9,@-r15
 sts.l pr,@-r15
 mov r6,r9
 mov #14,r7
 ldi #168,r6
 ldi #BOXALLOC,r0
 jsr @r0
 nop
 mov r0,r8
 mov r0,r4
 bsr h_append
 mov r9,r5
 mov r8,r4
 bsr wrap
 mov #1,r5            ; the page marker must not start on a new line
 mov #14,r1
 mul.l r1,r0
 sts macl,r0
 mov.w r0,@(6,r8)
 ldi #0x40e,r0
 mov #1,r2
 mov.b r2,@(r0,r8)
 mov r8,r0
 lds.l @r15+,pr
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; char *itoa(r4 buf, r5 unsigned) : ASCII digits, returns end pointer
h_itoa:
 mov.l r8,@-r15
 sts.l pr,@-r15
 mov r4,r8
 mov #0,r7            ; digit count
it1:
 mov #0,r1            ; r1 = r5 % 10, r3 = r5 / 10
 mov r5,r3
 mov #10,r2
 mov #32,r6
it2:
 shll r3
 rotcl r1
 cmp/hs r2,r1
 bf it3
 sub r2,r1
 add #1,r3
it3:
 dt r6
 bf it2
 add #48,r1
 mov.l r1,@-r15
 mov r3,r5
 add #1,r7
 tst r5,r5
 bf it1
it7:
 mov.l @r15+,r1
 mov.b r1,@r8
 dt r7
 bf/s it7
 add #1,r8
 mov #0,r1
 mov.b r1,@r8
 mov r8,r0
 lds.l @r15+,pr
 rts
 mov.l @r15+,r8

; char *name(r4 codes[6]) : English spelling from the table, else the codes one by one
h_name:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov #0,r8            ; lo
 ldi #NAME_COUNT,r9   ; hi
 ldi #NAME_KEYS,r10
nm1:
 cmp/hs r9,r8
 bt nm_miss
 mov r8,r3
 add r9,r3
 shlr r3              ; mid
 mov r3,r0
 shll2 r0
 shll r0              ; *8
 add r10,r0
 mov r0,r5
 mov r4,r6
 mov #6,r7
nm2:
 mov.b @r5+,r1
 mov.b @r6+,r2
 extu.b r1,r1
 extu.b r2,r2
 cmp/eq r1,r2
 bf nm3
 tst r2,r2
 bt nm_hit
 dt r7
 bf nm2
nm_hit:
 mov.w @(6,r0),r0
 extu.w r0,r0
 shll r0
 ldi #NAME_STR,r1
 bra nm_ret
 add r1,r0
nm3:
 cmp/hi r1,r2
 bf nm4
 mov r3,r8
 bra nm1
 add #1,r8
nm4:
 bra nm1
 mov r3,r9
nm_miss:
 ldi #NAME_ROT,r1
 mov.l @r1,r0
 add #1,r0
 and #15,r0
 mov.l r0,@r1
 shll2 r0
 shll2 r0
 shll r0              ; *32
 ldi #NAME_BUF,r1
 add r1,r0
 mov r0,r11
 mov r0,r5
 mov #6,r7
 mov r4,r6
nm5:
 mov.b @r6+,r2
 extu.b r2,r2
 tst r2,r2
 bt nm7
 shll2 r2
 ldi #CODE_STR,r1     ; 4 bytes per code: up to 4 letters, NUL padded
 add r1,r2
 mov #4,r3
nm6:
 mov.b @r2+,r1
 tst r1,r1
 bt nm8
 mov.b r1,@r5
 add #1,r5
 dt r3
 bf nm6
nm8:
 dt r7
 bf nm5
nm7:
 mov #0,r1
 mov.b r1,@r5
 mov r11,r0
nm_ret:
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; char *colourname(r4 colour index, r5 codes) : "&c" name "&1"
h_namecol:
 mov.l r8,@-r15
 sts.l pr,@-r15
 mov r4,r8
 bsr h_name
 mov r5,r4
 mov r0,r5
 ldi #COL_ROT,r1
 mov.l @r1,r0
 add #1,r0
 and #7,r0
 mov.l r0,@r1
 shll2 r0
 shll2 r0
 shll r0
 ldi #COL_BUF,r1
 add r1,r0
 mov r0,r4
 mov r0,r6
 mov #38,r1
 mov.b r1,@r4
 add #1,r4
 ldi #COLCHARS,r2
 mov r8,r0
 mov.b @(r0,r2),r1
 mov.b r1,@r4
 add #1,r4
nc1:
 mov.b @r5+,r1
 tst r1,r1
 bt nc2
 mov.b r1,@r4
 bra nc1
 add #1,r4
nc2:
 mov #38,r1
 mov.b r1,@r4
 add #1,r4
 mov #49,r1
 mov.b r1,@r4
 add #1,r4
 mov #0,r1
 mov.b r1,@r4
 mov r6,r0
 lds.l @r15+,pr
 rts
 mov.l @r15+,r8
 .pool

; void nametag(r4 x, r5 y, r6 codes[6], r7 palette) : English name in the 8 px tag font on the red plaque
h_tag:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 sts.l pr,@-r15
 ldi #TAG_PAL,r0
 mov.l r7,@r0
 mov r4,r8
 mov r5,r9
 add #-18,r9
 bsr h_name
 mov r6,r4
 mov r0,r10
 mov r0,r3
 mov #0,r12           ; width
tg1:
 mov.b @r3+,r0
 tst r0,r0
 bt tg3
 cmp/pz r0
 bf tg2
 add r0,r0
 ldi #TAGMAP+1,r1
 mov.b @(r0,r1),r0
 bra tg1
 add r0,r12
tg2:
 add #1,r3
 bra tg1
 add #8,r12
tg3:
 mov r12,r0
 shlr r0
 mov r8,r11
 add #4,r11
 sub r0,r11           ; first glyph x
tg4:
 mov.b @r10,r0
 tst r0,r0
 bt tg7
 cmp/pz r0
 bf tg5
 add #1,r10
 add r0,r0
 ldi #TAGMAP,r1
 mov.b @(r0,r1),r6
 extu.b r6,r6
 add #1,r1
 mov.b @(r0,r1),r0
 bra tg6
 mov r11,r4
tg5:
 bsr h_glyph
 mov r10,r4
 add #2,r10
 mov r0,r6
 mov #8,r0
 mov r11,r4
tg6:
 add r0,r11
 ldi #TAGGLYPH,r1
 jsr @r1
 mov r9,r5
 bra tg4
 nop
tg7:                  ; plaque for n = clamp((w+5)/8, 1, 6) letters of 8 px
 mov r12,r0
 add #5,r0
 shlr2 r0
 shlr r0
 mov #1,r1
 cmp/ge r1,r0
 bt tg8
 mov r1,r0
tg8:
 mov #6,r1
 cmp/gt r1,r0
 bf tg9
 mov r1,r0
tg9:
 add #-1,r0
 shll2 r0             ; 4*(n-1): table offset and half the extra width
 mov r8,r5
 sub r0,r5
 ldi #TAG_PLAQUE,r1
 mov.l @(r0,r1),r4
 ldi #0x8c155528,r1
 mov.l @r1,r1
 add r1,r4
 ldi #0x8c309950,r1
 mov.b @r1,r2
 ldi #0x8c30994e,r1
 mov.b r2,@r1
 ldi #TAG_PAL,r1
 mov.l @r1,r2
 shll2 r2
 shll2 r2
 ldi #0x8c30994f,r1
 mov.b r2,@r1
 ldi #0x8c12c91c,r1
 jsr @r1
 mov r9,r6
 ldi #0x8c30994f,r1
 mov #0,r2
 mov.b r2,@r1
 lds.l @r15+,pr
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; void entrycells(r4 codes[6]) : name being typed, one letter per 12 px box (x 136, y 58)
h_cells:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 sts.l pr,@-r15
 mov r4,r9
 mov #6,r7
 ldi #LATIN,r1
ec1:
 mov.b @r4+,r0
 extu.b r0,r0
 tst r0,r0
 bt ec2
 mov.b @(r0,r1),r0
 tst r0,r0
 bt ec7               ; Japanese spelling: show the English name instead
 dt r7
 bf ec1
ec2:
 mov #6,r10
 ldi #136,r8
ec3:
 mov.b @r9+,r0
 extu.b r0,r0
 tst r0,r0
 bt ec9
 mov r0,r11
 mov r0,r4
 ldi #GLYPHW,r0
 jsr @r0
 nop
 mov #13,r4           ; centre in the box
 sub r0,r4
 shlr r4
 add r8,r4
 mov r11,r6
 ldi #DRAWGLYPH,r0
 jsr @r0
 mov #58,r5
 add #12,r8
 dt r10
 bf ec3
 bra ec9
 nop
ec7:
 bsr h_name
 mov r9,r4
 mov r0,r6
 ldi #136,r4
 bsr h_draw
 mov #58,r5
ec9:
 lds.l @r15+,pr
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
 .pool

; boot: runs before the C startup clears BSS.  Copies the pack above the BSS (uncached), then starts the game.
