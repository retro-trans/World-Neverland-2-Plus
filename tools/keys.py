"""Latin keyboards.  Passwords keep the game's 64 kana codes (saved data and arithmetic unchanged); the glyph art of those kana
becomes a 12 px wide Latin character, in the order of the on-screen keyboard.  The name keyboard stores the letter codes chosen by build.py."""
KANA='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわんがぎぐげござじずぜぞだでどばびぶべぼ'
LATIN='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+'abcdefghijkmnopqrstuvwxyz'+'23456789'+'+-?♪'      # no l, 0, 1: easily mistaken for I, O
assert len(KANA)==len(LATIN)==63
MONO=dict(zip(KANA,LATIN));MONO.update({'ァ':'l','ィ':'0','ゥ':'1','ェ':'.','ォ':'!'})
SHOW={v:k for k,v in MONO.items()}
SECRET={'133e18':'NoTraining★YetMightyData★Heehee★ByNabe','133e65':'MySonBeStrongAndKind★ThisIsMyWish★ByK','133eb0':'NearestToHeaven★SoYouAreAStar'}
ROWS=['ABCDE abcde 12345  ','FGHIJ fghij 67890  ','KLMNO klmno -.?!~  ','PQRST pqrst ★♪▼    ','UVWXY uvwxy       b','Z     z           e']
STR=(0x142edc,0x142eff,0x142f22,0x142f45,0x142f68,0x142f8f);CODES=(0x142e7c,0x14b75c)      # one copy per keyboard screen (0x1bc02c and 0x1c4d08 look alike but index the save-description romaji)
def show(t):return ''.join({' ':'\u3000','~':'～'}.get(c) or SHOW.get(c,c) for c in t)
def strings():
    e={k:show(v) for k,v in SECRET.items()}
    for o,r in zip(STR,ROWS):
        r=r.rstrip();tail={'b':'ｂ','e':'ｅ'}.get(r[-1]) if len(r)==19 else None
        e['%06x'%o]=show(r[:17].rstrip() if not tail else r[:18])+(tail or '')
    return e
def table(b):
    cs=b.cs;sp=0x20
    code=lambda c:sp if c==' ' else b.lettercode[c] if c in b.lettercode else cs.index({'~':'～','-':'－','.':'．','?':'？','!':'！'}.get(c) or (chr(ord(c)+0xfee0) if c.isdigit() else c))
    for i,r in enumerate(ROWS):
        r=r.ljust(19);k=r[0:5]+r[6:11]+r[12:17]
        for t in CODES:
            assert b.O[t:t+5]==bytes.fromhex('b1b2b3b4b5')
            for j,c in enumerate(k):b.D[t+16*i+j]=code(c)
