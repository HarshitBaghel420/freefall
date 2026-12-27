import sys,time,os,json,subprocess,ctypes,hashlib
from pathlib import Path
from datetime import datetime,timezone
import win32gui as w,win32con as wc,win32process
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from clients.windows.desktop.window import Panel
from PIL import Image,ImageDraw,ImageFont
root=Path('.scratch/3045')
root.mkdir(exist_ok=True)
tag=sys.argv[1]
out=root/tag
out.mkdir(exist_ok=False)
def pads():
    found=[]
    def visit(h,_):
        if w.GetClassName(h)=='Notepad' and w.IsWindowVisible(h): found.append(h)
    w.EnumWindows(visit,None)
    return found
def examine():
    handles=[h for h in pads() if h not in existing]
    if len(handles)!=1: return ('absent' if not handles else 'multiple',None)
    h=handles[0]
    docs=[]
    def visit(k,_):
        if w.IsWindowVisible(k) and w.GetClassName(k)=='RichEditD2DPT': docs.append(k)
    w.EnumChildWindows(h,visit,None)
    for k in docs:
        if w.SendMessage(k,wc.WM_GETTEXTLENGTH,0,0)==2:
            buf=ctypes.create_unicode_buffer(4)
            ctypes.windll.user32.SendMessageW(k,wc.WM_GETTEXT,4,buf)
            if buf.value=='hi': return 'exact hi',k
    return 'open',None
existing=set(pads())
prompt='Issue only ONE action per turn, then end the turn to observe a fresh screen before each next action. Do not batch actions. Open Notepad using Windows Start search. Press win, type Notepad, then press Return. Wait for a NEW blank Notepad window in front, then type exactly the two lowercase letters hi. Do not save, press Enter after hi, edit existing text or use any other app. Once hi is visible, report success using done only. Stop if unsure.'
app=QApplication([])
app.setQuitOnLastWindowClosed(False)
p=Panel()
assert p.provider.startswith('chatgpt:')
p.show()
p.choose('drive')
assert p.mode=='drive' and not p.demo
p.editor.setText(prompt)
log=(out/'run.jsonl').open('x',encoding='utf-8')
def event(kind,value):
    entry=dict(utc=datetime.now(timezone.utc).isoformat(timespec='milliseconds'),kind=kind,value=value)
    print(json.dumps(entry),file=log,flush=True)
event('task',prompt)
event('provider',p.provider)
print("Saved planner",p.provider,flush=True)
from clients.windows.desktop.runtime import DesktopSession
import win32api
def foreground():
    h=w.GetForegroundWindow()
    try:
        pid=win32process.GetWindowThreadProcessId(h)[1]
        with_handle=win32api.OpenProcess(0x1000,False,pid)
        path=ctypes.create_unicode_buffer(2048)
        n=ctypes.c_ulong(2048)
        if ctypes.windll.kernel32.QueryFullProcessImageNameW(ctypes.c_void_p(int(with_handle)),0,path,ctypes.byref(n)):
            image=Path(path.value)
            if image.name.lower() in ('searchhost.exe','startmenuexperiencehost.exe','searchapp.exe') and image.parents[1]==Path(os.environ['WINDIR'])/'SystemApps':
                return 'shell'
            if image.name.lower()=='notepad.exe' and [k for k in pads() if k not in existing]==[h]:
                docs=[]
                def check(k,_):
                    if w.IsWindowVisible(k) and w.GetClassName(k) in ('RichEditD2DPT','Edit'): docs.append(k)
                w.EnumChildWindows(h,check,None)
                if len(docs)==1 and w.SendMessage(docs[0],wc.WM_GETTEXTLENGTH,0,0)==0:
                    return 'blank notepad'
                return 'notepad'
    except Exception: pass
    return 'other'
original=DesktopSession.request
stage=0
async def guarded(self,key,kind,timeout,**data):
    global stage
    if kind=='confirm.request':
        event('prompt target',foreground())
        result=await original(self,key,kind,timeout,**data)
        event('answer',[bool(result),foreground()])
        return result
    if kind!='computer.commands':
        return await original(self,key,kind,timeout,**data)
    cmds=data['cmds']
    line=cmds[0]['line'].strip() if len(cmds)==1 else ''
    if line.startswith(('wait ','say ','done ')) or line=='done':
        return await original(self,key,kind,timeout,**data)
    target=foreground()
    allowed=[('press win','press win+s','press ctrl+esc'),('type "Notepad"',),('press return','press enter'),('type "hi"',)]
    event('preflight',[stage,target])
    if stage>=4 or line not in allowed[stage] or (stage in (1,2) and target!='shell') or (stage==3 and target!='blank notepad'):
        event('stopped','outside test scope: '+line.split(' ')[0][:12])
        return {'ok':False,'error':'off_target_window: test scope'}
    result=await original(self,key,kind,timeout,**data)
    if result and result.get('ok'): stage+=1; event('completed step',stage)
    return result
DesktopSession.request=guarded
event('existing windows excluded',len(existing))
actions=[]
old=p.handle
def watch(k,v):
    if k=='activity':
        line=v['line']
        safe=line if line.lower() in ('press ctrl+n','press control+n','press win','press return','press enter','type "notepad"','type "hi"','press win+s','press ctrl+esc') else line.split(' ')[0]+' [details omitted]'
        actions.append(safe)
        event('command',safe)
    elif k=='result': event('ack',{'ok':v['ok'],'error':str(v['error'])[:80]})
    elif k=='error': event('error',str(v['message'])[:160])
    elif k=='task.updated':event('task',v['state'])
    old(k,v)
p.handle=watch
p.submit()
assert p.worker
start=time.monotonic()
state=None
frames=0
last=None
def observe():
    global state,frames,last
    current,editor=examine()
    if state!=current:
        state=current
        event('notepad',current)
    foreground=w.GetForegroundWindow()
    if foreground:
        cls=w.GetClassName(foreground)
        focus=cls if cls in ('Notepad','Windows.UI.Core.CoreWindow','Shell_TrayWnd','Progman','#32770','WorkerW') else 'other'
        if focus!=last:
            last=focus
            event('foreground_class',focus)
    # Only save the live Freefall task panel. No whole-screen video.
    if p.worker or frames==0:
        p.grab().save(str(out/f'panel-{frames:04d}.png'))
        frames+=1
    if p.worker:
        if time.monotonic()-start > 275 and not p.worker.cancelled: p.stop()
        return
    event('panel',p.status.text())
    print('Result',p.status.text(),current,actions,flush=True)
    for line in p.log.toPlainText().splitlines():
        if any(x in line.lower() for x in ('mapping','failed','denied','refused','stopped','timed out')): print(line[:160])
    log.close()
    p.tray.hide()
    app.exit(0 if current=='exact hi' and stage==4 and p.status.text()=='Finished' and not p.failed else 1)
timer=QTimer()
timer.timeout.connect(observe)
timer.start(500)
sys.exit(app.exec())
