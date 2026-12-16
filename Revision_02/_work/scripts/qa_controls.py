"""Exercise each author field in a throwaway copy and verify actual Word save/reopen."""
from pathlib import Path
import tempfile,hashlib,shutil
import win32com.client as win
P=Path(__file__).resolve().parents[2]
w=win.DispatchEx('Word.Application')
try:
 w.Visible=False;w.DisplayAlerts=0;w.AutomationSecurity=3
 print(w.Version,w.Build,flush=True)
 for name,n in [('OE_Author_Workbook',12)]:
    f=P/'01_Manuscript'/(name+'.docx')
    before=hashlib.sha256(f.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(dir=P/'_work/temp') as folder:
        q=Path(folder)/f.name;shutil.copyfile(f,q)
        d=w.Documents.Open(str(q),ReadOnly=False,AddToRecentFiles=False,Visible=False,OpenAndRepair=False)
        try:
            assert d.ContentControls.Count==n
            keys={}
            for i in range(1,n+1):
                c=d.ContentControls(i)
                assert c.ShowingPlaceholderText and not c.LockContents and not c.LockContentControl,(name,i,c.Tag)
                assert c.Tag not in keys
                val='QA '+c.Tag+' — 作者填写 '+str(i)
                keys[c.Tag]=val
                c.Range.Text=val
                assert not c.ShowingPlaceholderText,(name,i)
            d.Save()
        finally:d.Close(0)
        d=w.Documents.Open(str(q),ReadOnly=True,AddToRecentFiles=False,Visible=False,OpenAndRepair=False)
        try:
            assert d.ContentControls.Count==n
            for i in range(1,n+1):
                c=d.ContentControls(i)
                assert not c.ShowingPlaceholderText and c.Range.Text.rstrip('\r')==keys[c.Tag],(c.Tag,c.Range.Text)
            print('PASS',name,n,'rich text fields can be replaced, saved and read back in Word.',flush=True)
        finally:d.Close(0)
    assert before==hashlib.sha256(f.read_bytes()).hexdigest()
finally:
 w.Quit(0)

