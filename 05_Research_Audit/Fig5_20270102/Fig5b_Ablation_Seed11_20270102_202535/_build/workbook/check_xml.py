from pathlib import Path as P
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json,math
base=P(__file__).resolve().parents[2]
file=next((base/'outputs').glob('*/Fig5b.xlsx'))
raw=json.loads((base/'09_Origin_Data/Fig5b.json').read_text(encoding='utf8'))
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def tag(x):return ns+x
with ZipFile(file) as z:
 assert z.testzip() is None
 wb=ET.fromstring(z.read('xl/workbook.xml'))
 sheets=[x.attrib['name'] for x in wb.find(tag('sheets'))]
 assert sheets==['Fig5b','验证','模块','结构','耗时','收敛']
 assert not [x for x in z.namelist() if 'xl/charts/' in x or 'xl/externalLinks/' in x]
 styles=ET.fromstring(z.read('xl/styles.xml'))
 fontlist=styles.find(tag('fonts'))
 def font(x):
  f=styles.find(tag('cellXfs'))[int(x.get('s','0'))]
  face=fontlist[int(f.get('fontId','0'))]
  return (face.find(tag('name')).get('val'),float(face.find(tag('sz')).get('val')))
 for ix,name in enumerate(sheets,1):
  root=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%ix))
  tags=[x.tag.split('}')[1]for x in list(root)]
  positions=[tags.index(x)for x in ['hyperlinks','printOptions','pageMargins','pageSetup','drawing']if x in tags]
  assert positions==sorted(positions)
  assert all(tags.count(x)<=1 for x in ['hyperlinks','printOptions','pageMargins','pageSetup','drawing'])
  assert all(len(v.findall(tag('pane')))<=1 for v in root.iter(tag('sheetView')))
  cells={x.attrib['r']:x for x in root.iter(tag('c'))}
  assert not any(x.get('t')=='e' for x in cells.values())
  print(name,'cells',len(cells),'panes',[v.attrib for v in root.iter(tag('pane'))])
  print('fonts', {k:font(cells[k]) for k in (['B2','B3','B5','B6','F6','D14'] if ix==1 else ['A1','A2','B2'])})
  if ix==1:
   for i,r in enumerate(raw):
    for j,key in [('F','routed_channels'),('G','crossings'),('H','transitions'),('I','length_m'),('J','runtime_s')]:
     if r[key] is not None:assert math.isclose(float(cells[j+str(6+i)].findtext(tag('v'))),r[key],abs_tol=1e-8)
    for j,v in [('C',r['unrouted']),('D',r['routed_fraction'])]:
     cell=cells[j+str(14+i)]
     assert cell.find(tag('f'))is not None and math.isclose(float(cell.findtext(tag('v'))),v,abs_tol=1e-10)
print('Saved XLSX OK',file)

