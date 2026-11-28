from pathlib import Path
from io import BytesIO
import re
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from pypdf import PdfReader, PdfWriter

root = Path(__file__).resolve().parent
dest = root / 'Mauker-U1-firmware-test-complete.pdf'
steps = ['step-1/ssh-output.txt', 'step-2/ssh-output.txt',
         'step-3/ssh-output-before-recovery.txt', 'step-4/ssh-output.txt']
logs = [(root / path).read_text() for path in steps]
checks = [dict(re.findall(r'^([MR][1-4]) — .*?: (\d+)$', log, re.M)) for log in logs]
buf = BytesIO()
c = Canvas(buf, pagesize=(612,792))
navy, teal, ink, faint = '#16394b', '#16746c', '#233440', '#edf4f4'

def text(x,y,string,size=10,font='Helvetica',color=ink):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    c.drawString(x,y,string)

def para(y,body):
    p=Paragraph(body,ParagraphStyle('Report',fontName='Helvetica',fontSize=10.5,leading=14,textColor=HexColor(ink)))
    _, h=p.wrap(528,200)
    p.drawOn(c,42,y-h)
    return y-h-9

def heading(title,sub):
    text(42,750,'BESPOK3D  /  U1 FIRMWARE TEST',9,'Helvetica-Bold',teal)
    text(42,715,title,25,'Helvetica-Bold',navy)
    text(42,692,sub,10)
    c.setStrokeColor(HexColor('#b6cccc'))
    c.line(42,677,570,677)

def page(number):
    text(42,27,'Cameron  /  Snappy  /  5 November 2026',9,color=teal)
    text(540,27,str(number),9,color=teal)
    c.showPage()

heading('Firmware 2.0 to 2.1','Snapmaker U1 (Snappy)   |   Bespok3d desktop 0.7.6-beta   |   daemon 0.14.0   |   jinni 0.1.11')
y=para(659,'<b>Firmware 2.1 removed all six tested Klipper patches.</b> The printer card offered Recover. Cameron used that button, Bespok3d reapplied the plugins, and all six patches returned. Both resonance tests then passed.')
y=para(y,'<b>Firmware builds</b> &nbsp; 2.0.0.205_20260914173503 &nbsp; to &nbsp; 2.1.0.157_20261028045538')
y-=9
cols=[42,244,328,410,489]
c.setFillColor(HexColor(navy)); c.rect(42,y-27,528,29,fill=1,stroke=0)
for x,label,sub in zip(cols,['Guide check','1  Baseline','2  Updated','3  Untouched','4  Recovered'],['','FW 2.0','FW 2.0','FW 2.1','FW 2.1']):
    text(x+6,y-10,label,9,'Helvetica-Bold','#ffffff')
    text(x+6,y-21,sub,8,color='#e0eded')
y-=28
labels=['M1   Resonance tester','M2   Firmware marker','M3   Toolhead','M4   Shaper calibrate','R1    RFID reader','R2    Filament detect','R3    Print task config']
for i,label in enumerate(labels):
    if i%2==0:
        c.setFillColor(HexColor(faint)); c.rect(42,y-22,528,22,fill=1,stroke=0)
    text(48,y-15,label)
    for x,data in zip(cols[1:],checks): text(x+9,y-15,data[label[:2]],10,'Helvetica-Bold')
    y-=22
y-=14
y=para(y,'M2 identifies the firmware. All other rows measure patch markers. Each baseline and recovered value matches the guide’s reference for that firmware.')
y=para(y,'<b>Plugin update.</b> The batch update displayed the Smoother Motion migration notice (0.1.3 to 0.1.5) and installed toolhead, shaper calibrate and resonance tester. Separate dependency prompt: unknown. U1 Base Layer 0.1.1 showed 6/6 installed and Smoother Motion 0.1.5 showed 3/3.')
y=para(y,'<b>After the firmware update.</b> The header still showed 30 installed, but the two collections showed 0/6 and 0/3. F2 contained only directory entries. Klipper startup before recovery was unconfirmed.')
y=para(y,'<b>After Recover.</b> Bespok3d reported that it restored the daemon, reapplied the plugins and restarted the printer. All six original-file backups then showed Nov 6 00:00 on the printer. Previously, three showed Sep 29 and the three motion backups showed Nov 5 after the plugin migration.')
y=para(y,'<b>Functional checks.</b> After homing, X and Y both completed at ACCEL_PER_HZ=40, restored input shaping and wrote CSVs (19:24:27 and 19:26:20 in Fluidd). DETECT_SPOOLS ran at 19:12:59. RFID material and colour verification was skipped.')
y=para(y,'<b>Other observation.</b> Fluidd logged Spoolman network-unreachable warnings during recovery (19:01). It later reported tracking spool 31 (19:21).')
if y<40: raise ValueError(f'Results overflow: {y}')
page(1)
heading('What Bespok3d displayed','Selected excerpts. The following pages show the full screenshots and command output for each step.')

def panel(file,box,x,y,w,h,title,caption):
    im=Image.open(root/file)
    if box: im=im.crop(tuple(round(f*s) for f,s in zip(box,[im.width,im.height]*2)))
    text(x,y,title,13,'Helvetica-Bold',navy)
    text(x,y-15,caption,9)
    c.drawImage(ImageReader(im),x,y-25-h,w,h,preserveAspectRatio=True,anchor='nw')

panel('step-2/migration-notice.png',None,42,651,255,161,'1   Migration offered','The dialog lists all three updates.')
text(311,651,'2   Collections installed',13,'Helvetica-Bold',navy)
text(311,636,'U1 Base Layer 6/6 and Smoother Motion 3/3.',9)
im=Image.open(root/'step-2/collections.png')
for i,(left,right) in enumerate([(.016,.495),(.504,.985)]):
    card=im.crop((int(im.width*left),int(im.height*.477),int(im.width*right),int(im.height*.569)))
    c.drawImage(ImageReader(card),311,565-i*65,259,58,preserveAspectRatio=True,anchor='nw')
panel('step-3/recovery-warning.png',(0,0,1,.104),42,436,528,88,'3   Firmware reset detected','The amber printer card and Recover button appeared on 2.1.')
panel('step-4/recovery-complete.png',(.285,.215,.727,.37),42,292,528,158,'4   Recovery complete','Bespok3d reported successful re-application and restart.')
para(94,'<b>Evidence by step</b> &nbsp; The appendix includes the baseline, plugin update, firmware update before recovery, recovery, and final Fluidd tests. Use the PDF bookmarks to jump to a step.')
page(2)

screens = [
    [('plugins-top', 'Installed plugins, upper list'), ('plugins-bottom', 'Installed plugins, lower list'),
     ('printer-card', 'Printer card and daemon version'), ('firmware-about', 'Starting firmware build')],
    [('migration-notice', 'Smoother Motion migration notice'), ('update-result', 'Plugin update result'),
     ('collections', 'Installed collections after migration')],
    [('recovery-warning', 'Firmware-reset warning before recovery'), ('firmware-about', 'Firmware 2.1 build')],
    [('daemon-restored', 'Daemon restoration'), ('recovery-complete', 'Recovery completion')], []
]
stages = ['Baseline on firmware 2.0', 'Plugins updated on firmware 2.0', 'Firmware 2.1 before recovery',
          'Firmware 2.1 after Recover', 'Fluidd functional tests']
console = 'step-5/fluidd-console-excerpts.txt'
bookmarks = [('Results sheet',0), ('App observations',1)]
log_pages = []
image_pages = []
for n, (stage, path, captures) in enumerate(zip(stages, steps+[console], screens), 1):
    title = f'Step {n}  /  {stage}'
    start = c.getPageNumber()-1
    bookmarks.append((title,start))
    content = (root/path).read_text()
    # Fixed-width wrapping preserves every character of the original listings.
    lines = []
    for line in content.splitlines():
        lines.extend([line[i:i+105] for i in range(0,len(line),105)] or [''])
    for offset in range(0, len(lines), 57):
        heading(title, ('Fluidd console excerpts' if n==5 else 'SSH output') +
                (' (continued)' if offset else '') + '   |   ' + path)
        for index, line in enumerate(lines[offset:offset+57]):
            text(42,655-index*10.5,line,8.25,'Courier')
        page(c.getPageNumber())
    log_pages.append((start,c.getPageNumber()-1,content))
    for file, caption in captures:
        heading(caption, title)
        image_pages.append(c.getPageNumber()-1)
        c.drawImage(str(root/f'step-{n}'/(file+'.png')),42,53,528,605,
                    preserveAspectRatio=True,anchor='n')
        page(c.getPageNumber())
c.save()
reader=PdfReader(buf)
writer=PdfWriter()
writer.append_pages_from_reader(reader)
for title,index in bookmarks: writer.add_outline_item(title,index)
writer.add_metadata({'/Title':'Snapmaker U1 firmware upgrade test','/Author':'Cameron'})
paths=steps+['step-5/fluidd-console-excerpts.txt']+[str(p.relative_to(root)) for p in sorted(root.glob('step-*/*.png'))]
for path in paths:
    writer.add_attachment(path.replace('/','_'),(root/path).read_bytes())
with dest.open('wb') as f: writer.write(f)
check=PdfReader(dest)
assert len(check.pages)==len(reader.pages)
for start,end,original in log_pages:
    body = ''.join(check.pages[i].extract_text() for i in range(start,end))
    # Compare the visible log rows independent of PDF line wrapping and page furniture.
    parts=[]
    for i in range(start,end):
        rendered=check.pages[i].extract_text().splitlines()
        parts.extend(rendered[3:-2])
    assert ''.join(''.join(parts).split())==''.join(original.split()), (start,end)
assert len(image_pages)==len(list(root.glob('step-*/*.png')))
for i in image_pages: assert len(check.pages[i].images)==1
for path in paths: assert check.attachments[path.replace('/','_')][0]==(root/path).read_bytes()
print(f'{len(check.pages)} pages, {len(paths)} verified attachments')
