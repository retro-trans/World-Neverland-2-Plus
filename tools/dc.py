"""Headless Flycast session for this project (silent audio, no window).
  dc.py start NAME [IMAGE] [--seed FILE ...]     (run in the background)
  dc.py NAME "adv 60; press A; shot; r32 0x8c010000 4"
Sessions live in %DC_HOME% (default: temp folder); screenshots are NNNN.png in the session folder."""
import os,sys,subprocess,socket,shutil,tempfile,glob,threading
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
HOME=os.environ.get('DC_HOME') or os.path.join(tempfile.gettempdir(),'wn2_dc')
EXE=os.environ.get('FLYCAST_HEADLESS',r'E:\Projects\flycast\build\host\Release\flycast.exe')
def serve(name,image,seeds):
    d=os.path.join(HOME,name);k=0
    while os.path.exists(d) and os.path.exists(os.path.join(d,'port')) is False and False:pass
    os.makedirs(os.path.join(d,'profile','data'),exist_ok=True)
    for s in seeds:shutil.copy(s,os.path.join(d,'profile','data'))
    p=subprocess.Popen([EXE,'--headless','--script',os.path.join(HERE,'dc.lua'),'--home','profile',os.path.abspath(image)],cwd=d,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(os.path.join(d,'stderr.log'),'wb'),text=True,encoding='utf-8',errors='replace',
        creationflags=subprocess.CREATE_NO_WINDOW)
    assert p.stdout.readline().strip()=='ready'
    s=socket.socket();s.bind(('127.0.0.1',0));s.listen(1)
    open(os.path.join(d,'port'),'w').write(str(s.getsockname()[1]));print('ready',d,flush=True)
    n=len(glob.glob(os.path.join(d,'*.png')));cmd=r=''
    while p.poll() is None:
        c,_=s.accept();f=c.makefile('rw',encoding='utf-8')
        for cmd in f.readline().strip().split(';'):
            cmd=cmd.strip()
            if not cmd:continue
            if cmd=='shot':n+=1;cmd='shot %04d.png'%n
            if cmd.split()[0]=='tap':          # tap BTN [settle] : press 4, wait
                w=cmd.split();seq=['press %s 4'%w[1],'adv %s'%(w[2] if len(w)>2 else 20)]
            else:seq=[cmd]
            for q in seq:
                p.stdin.write(q+'\n');p.stdin.flush();r=p.stdout.readline()
                if not r:break
                r=r.strip()
                if r!='ok' or q.startswith('shot'):f.write(q+' -> '+r+'\n')
        f.flush();c.shutdown(socket.SHUT_WR);c.close()
        if cmd=='quit' or not r:
            try:p.wait(10)
            except subprocess.TimeoutExpired:p.kill()
            break
    os.remove(os.path.join(d,'port'))
def send(name,line,t=110):
    d=os.path.join(HOME,name);c=socket.create_connection(('127.0.0.1',int(open(os.path.join(d,'port')).read())));c.settimeout(t)
    c.sendall((line+'\n').encode());o=b''
    while True:
        b=c.recv(65536)
        if not b:break
        o+=b
    return o.decode()
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='start':
        seeds=[];r=[]
        i=1
        while i<len(a):
            if a[i]=='--seed':seeds.append(a[i+1]);i+=2
            else:r.append(a[i]);i+=1
        img=r[1] if len(r)>1 else glob.glob(os.path.join(glob.escape(ROOT),'*.cue'))[0]
        serve(r[0],img,seeds)
    else:
        os.environ['PYTHONIOENCODING']='utf-8';print(send(a[0],a[1]),end='')
