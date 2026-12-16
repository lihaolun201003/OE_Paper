"""Open generated snapshots in a separate noninteractive Word instance, export print PDFs, render via Poppler."""
from pathlib import Path
import subprocess,sys,time,os,shutil
import win32com.client as client
P=Path(__file__).resolve().parents[2]
word=client.DispatchEx("Word.Application")
try:
    word.Visible=False
    word.DisplayAlerts=0
    word.AutomationSecurity=3
    print("Word",word.Version,word.Build,flush=True)
    for arg in sys.argv[1:]:
        src=(P/arg).resolve()
        assert src.is_relative_to(P) and src.is_file()
        out=(P/'_work/template/render' if 'template' in src.stem else P/'_work/render'/src.stem)
        out.mkdir(parents=True,exist_ok=True)
        pdf=(out/(src.stem+'.pdf')) if src.name!='OE_Internal_Research_Draft_EN.docx' else (src.with_suffix('.pdf'))
        d=word.Documents.Open(str(src),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,Visible=False,OpenAndRepair=False,NoEncodingDialog=True)
        try:
            if 'template' not in src.stem:
                for section in d.Sections:
                    section.Footers(1).Range.Fields.Update()
            d.Repaginate()
            print(src.name,d.ComputeStatistics(2),'pages',d.OMaths.Count,'equations',d.InlineShapes.Count,'figures',d.Tables.Count,'tables',d.ContentControls.Count,'controls',flush=True)
            if d.ContentControls.Count>0:
                sample=d.ContentControls(d.ContentControls.Count)
                assert sample.ShowingPlaceholderText
                print('Last control',sample.Tag,sample.Range.Text,flush=True)
            d.ExportAsFixedFormat(OutputFileName=str(pdf),ExportFormat=17,OpenAfterExport=False,OptimizeFor=0,IncludeDocProps=False,CreateBookmarks=1,DocStructureTags=True,BitmapMissingFonts=True,UseISO19005_1=False)
        finally:d.Close(0)
        if src.name in ('OE_Internal_Research_Draft_EN.docx','OE_Chinese_Research_Draft.docx','Supplement_1.docx'):
            shutil.copyfile(pdf,out/'word_source.pdf')
        if src.name in ('Supplement_1.docx','OE_Chinese_Research_Draft.docx','OE_Author_Workbook.docx','OE_Author_Starter.docx','导师讨论提纲.docx'):
            shutil.copyfile(pdf,src.with_suffix('.pdf'))
        for prior in out.glob('p-*.png'):
            if prior.stem[2:].isdigit() and prior.resolve().is_relative_to(P/'_work/render'):prior.unlink()
        subprocess.run(['pdftoppm','-png','-r',os.environ.get('QA_DPI','108'),str(pdf),str(out/'p')],check=True)
        if src.name in ('OE_Internal_Research_Draft_EN.docx','OE_Chinese_Research_Draft.docx','Supplement_1.docx'):
            before=out/'word_preview';before.mkdir(exist_ok=True)
            for shot in out.glob('p-*.png'):shutil.copyfile(shot,before/shot.name)
        print(pdf.name,pdf.stat().st_size,flush=True)
finally:word.Quit(0)

