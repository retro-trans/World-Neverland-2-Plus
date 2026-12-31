"""Open one of the game's own full screens from anywhere:  screen.py SESSION UPDATE DRAW [frames]
Every information screen of the game is started by 8c01de98(update, draw)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import dbg
def show(name,upd,draw,n=60):
    g=dbg.Game(name);g.halt();g.cmd('clear');g.cmd('w32 0x8c347070 0; w32 0x8c347074 0');g.call(0x8c01de98,upd,draw);return g.cmd('adv %d; shot'%n)
if __name__=='__main__':print(show(sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16),*map(int,sys.argv[4:5])).strip().split('\n')[-1])
