"""Screen positions changed for English word order.  Every entry is checked against the original value first."""
W=[ # address, old 16-bit word, new word
 (0x8c02e1c0,0xe43c,0xe452),(0x8c02e1e0,0xe44c,0xe43c),      # league calendar: "Day" x60, number x82
 # tournament bracket, day of the next match: picture "Day" at x-5, number at x+9, swords stay at x-3
 (0x8c02ace2,0xe00a,0x6e43),(0x8c02ace4,0x3067,0x7efb),(0x8c02ace6,0x8b03,0x7409),(0x8c02ace8,0x6e43,0xe00a),(0x8c02acea,0x7e07,0x3067),(0x8c02acec,0xa003,0x8d03),(0x8c02acee,0xe701,0xe701),(0x8c02acf0,0x6e43,0xe702),(0x8c02acf2,0x7e0a,0x9),(0x8c02acf4,0xe702,0x9),(0x8c02ad26,0x7ef6,0x7e02),
]
L=[ # address of a 32-bit literal, old, new
 (0x8c02b8f4,0xdc,0xb2),      # "Gaachi Urg Chief's Shop": title of a shop panel
 (0x8c112fb8,0xc4,0xd8),(0x8c112fc4,0xd4,0xc4),(0x8c10cf0c,0xc4,0xd8),(0x8c10cf18,0xd4,0xc4),      # birthday: "Day" x196, number x216
]
def apply(b):
    import struct
    for a,o,n in W:
        q=a-0x8c010000;assert struct.unpack_from('<H',b.O,q)[0]==o,hex(a);struct.pack_into('<H',b.D,q,n)
    for a,o,n in L:assert b.r32(a)==o,hex(a);b.w32(a,n)
    records(b)
def records(b):
    """National Records and Gossip Rankings: every heading is a row of up to three label pictures at positions
    from a table.  Choose the pictures that read well in English and place them side by side, centred in the column."""
    import struct,labels
    SHEET=1954;TITLES,SERVICE,RANK=265,328,309
    T={i-SHEET:t for i,k,t in labels.rows() if k in('chip','fit')};w=lambda i:labels.tag(T[i]).shape[1]+4
    for k in range(18):
        o=0x12fa48+32*k;e=list(struct.unpack_from('<8i',b.O,o));ids=[i for i in(e[2],e[4],e[6]) if i]
        assert ids[0] in(260,261,269,270),ids
        if k<3:ids=[ids[1],SERVICE]                 # "Chair Service", how often in office
        elif k<9:ids=[ids[1],TITLES]                # "Kork Cup Titles"
        elif k==11:ids=[260,264]                    # "Most KO"
        elif k==15:ids=ids[:2]                      # "Youngest DD Cup"
        ws=[w(i) if i in T else 16 for i in ids];x=(72,160,248)[k%3]-(sum(ws)+len(ws)-1)//2
        assert sum(ws)<=86,(k,ids,ws)
        p=[]
        for i,n in zip(ids,ws):p.append((x,i));x+=n+1
        p+=[(0,0)]*(3-len(p));struct.pack_into('<7i',b.D,o,p[0][0],e[1],p[0][1],*p[1],*p[2])
    o=0x12fca4;e=struct.unpack_from('<5i',b.O,o);assert e[4]==RANK
    struct.pack_into('<i',b.D,o+12,e[0]+w(e[2])+1)
