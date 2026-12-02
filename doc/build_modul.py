from pathlib import Path
import math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Polygon, FancyArrowPatch, Arc

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parent
FIG = ROOT / 'figures'
FIG.mkdir(exist_ok=True)
OUT = ROOT / 'modul-robot-mobile.docx'
LOGO = Path('/home/arilix/Pictures/Screenshots/Screenshot from 2026-12-02 09-29-48.png')
NAVY = '#17324D'
BLUE = '#247BA0'
RED = '#C83E4D'
GOLD = '#E9A23B'
INK = '#24313A'
PALE = '#EDF3F7'
MUTED = '#5D6B75'


def save_architecture():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.6); ax.axis('off')
    boxes = [
        (0.15, 1.2, 2.5, 1.15, 'Laptop', 'ROS 2 Humble + micro-ROS Agent\nobstacle_avoider.py', '#E9F1F6'),
        (3.35, 1.2, 2.0, 1.15, 'ESP32 DevKit V1', 'firmware micro-ROS', '#E6F2F2'),
        (6.05, 1.2, 1.55, 1.15, 'L298N', 'ENA/ENB + IN1..IN4', '#FFF1DF'),
        (8.2, 1.2, 1.65, 1.15, '4 motor DC', '2 kiri + 2 kanan', '#F8E9E9'),
    ]
    for x, y, w, h, title, sub, color in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=0.12',
                                    linewidth=1.5,edgecolor=NAVY,facecolor=color))
        ax.text(x+w/2,y+0.82,title,ha='center',va='center',fontsize=11.5,fontweight='bold',color=NAVY)
        ax.text(x+w/2,y+0.36,sub,ha='center',va='center',fontsize=8.3,color=INK,linespacing=1.4)
    ax.add_patch(FancyArrowPatch((2.7,1.95),(3.3,1.95),arrowstyle='<|-|>',mutation_scale=13,lw=1.7,color=BLUE))
    ax.text(3.0,2.5,'USB Serial\n115200 baud',ha='center',fontsize=8.3,color=BLUE)
    ax.add_patch(FancyArrowPatch((5.4,1.78),(6.0,1.78),arrowstyle='-|>',mutation_scale=13,lw=1.7,color=BLUE))
    ax.text(5.7,2.5,'PWM +\narah',ha='center',fontsize=8.3,color=BLUE)
    ax.add_patch(FancyArrowPatch((7.65,1.78),(8.15,1.78),arrowstyle='-|>',mutation_scale=13,lw=1.7,color=BLUE))
    ax.add_patch(FancyBboxPatch((3.45,0.1),1.8,0.72,boxstyle='round,pad=0.03,rounding_size=0.1',
                                linewidth=1.2,edgecolor=RED,facecolor='#FBF0F0'))
    ax.text(4.35,0.57,'HC-SR04 depan',ha='center',fontsize=9,fontweight='bold',color=NAVY)
    ax.text(4.35,0.28,'TRIG 32 · ECHO 35',ha='center',fontsize=8,color=INK)
    ax.add_patch(FancyArrowPatch((4.35,0.86),(4.35,1.16),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=RED))
    ax.text(6.4,0.45,'/ultrasonic_distance (cm)  ESP32 → laptop\n/cmd_vel (Twist)  laptop → ESP32',fontsize=8.3,color=MUTED,va='center',linespacing=1.5)
    ax.text(5,3.3,'Arsitektur sistem robot 4 roda',ha='center',fontsize=13,fontweight='bold',color=NAVY)
    fig.tight_layout(); fig.savefig(FIG/'arsitektur-sistem.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)


def save_diff_drive():
    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    ax.set_xlim(-2.1,2.1); ax.set_ylim(-1.7,1.7); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((-0.75,-0.55),1.5,1.1,facecolor='#EAF1F5',edgecolor=NAVY,lw=2))
    # wheels
    ax.add_patch(Rectangle((-0.92,0.48),0.34,0.24,facecolor=INK,edgecolor=INK))
    ax.add_patch(Rectangle((0.58,0.48),0.34,0.24,facecolor=INK,edgecolor=INK))
    ax.add_patch(Rectangle((-0.92,-0.72),0.34,0.24,facecolor=INK,edgecolor=INK))
    ax.add_patch(Rectangle((0.58,-0.72),0.34,0.24,facecolor=INK,edgecolor=INK))
    ax.text(0,0.08,'base_link',ha='center',va='center',fontsize=12,fontweight='bold',color=NAVY)
    ax.add_patch(FancyArrowPatch((0,0),(1.45,0),arrowstyle='-|>',mutation_scale=18,lw=2,color=RED))
    ax.text(1.52,0.04,'x, maju',fontsize=10,color=RED,va='center')
    ax.add_patch(FancyArrowPatch((0,0),(0,1.25),arrowstyle='-|>',mutation_scale=18,lw=2,color=BLUE))
    ax.text(0.08,1.27,'y, kiri',fontsize=10,color=BLUE,va='bottom')
    ax.add_patch(Arc((0,0),1.25,1.25,theta1=25,theta2=125,color=GOLD,lw=2))
    ax.annotate('',xy=(-0.25,0.60),xytext=(-0.16,0.61),arrowprops=dict(arrowstyle='-|>',color=GOLD,lw=1.8))
    ax.text(-0.68,0.99,'ω positif: putar kiri',fontsize=9,color='#966000')
    ax.annotate('',xy=(-0.25,0.92),xytext=(-1.55,0.92),arrowprops=dict(arrowstyle='-|>',color=BLUE,lw=1.8))
    ax.annotate('',xy=(-0.25,-0.92),xytext=(-1.55,-0.92),arrowprops=dict(arrowstyle='-|>',color=BLUE,lw=1.8))
    ax.text(-1.4,1.02,'vL',fontsize=9,color=BLUE)
    ax.text(-1.4,-0.82,'vR',fontsize=9,color=BLUE)
    ax.annotate('',xy=(0.92,0.58),xytext=(-0.92,0.58),arrowprops=dict(arrowstyle='<->',color=MUTED,lw=1.2))
    ax.text(0,0.64,'B: jarak antar sisi roda',ha='center',va='bottom',fontsize=8,color=MUTED)
    ax.set_title('Model kinematika differential drive (tampak atas)',fontsize=13,fontweight='bold',color=NAVY,pad=8)
    fig.tight_layout(); fig.savefig(FIG/'kinematika-differential-drive.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)


def save_wiring():
    fig, ax = plt.subplots(figsize=(10,5.3))
    ax.set_xlim(0,10); ax.set_ylim(0,5.3); ax.axis('off')
    def box(x,y,w,h,title,subtitle='',fc='#F4F7F9',ec=NAVY):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=0.09',facecolor=fc,edgecolor=ec,lw=1.5))
        ax.text(x+w/2,y+h*0.65,title,ha='center',va='center',fontsize=10,fontweight='bold',color=NAVY)
        if subtitle: ax.text(x+w/2,y+h*0.30,subtitle,ha='center',va='center',fontsize=8,color=INK)
    box(3.65,1.75,2.4,1.45,'ESP32','PWM / GPIO / I²C','#E7F2F4')
    box(0.25,3.55,2.5,1.05,'L298N kiri','motor kiri depan + belakang','#FFF1DF')
    box(7.25,3.55,2.5,1.05,'L298N kanan','motor kanan depan + belakang','#FFF1DF')
    box(0.4,0.4,2.1,0.95,'IMU MPU','SDA 21 · SCL 22','#EDF3FA')
    box(7.45,0.4,2.1,0.95,'Ultrasonic','TRIG 4 · ECHO 35','#F9ECEC')
    box(3.6,4.15,2.5,0.85,'Catu motor','sesuai tegangan motor','#F4F0E7',ec=GOLD)
    # signal lines
    for a,b in [((3.7,2.8),(2.5,3.55)),((6.0,2.8),(7.5,3.55)),((2.5,0.88),(3.7,2.0)),((7.5,0.88),(6.0,2.0))]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=12,lw=1.5,color=BLUE,connectionstyle='arc3,rad=0.0'))
    ax.add_patch(FancyArrowPatch((4.45,4.15),(1.9,4.10),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=GOLD))
    ax.add_patch(FancyArrowPatch((5.25,4.15),(8.1,4.10),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=GOLD))
    ax.text(3.05,3.15,'arah + PWM',fontsize=8,color=BLUE,rotation=31)
    ax.text(6.25,3.15,'arah + PWM',fontsize=8,color=BLUE,rotation=-31)
    ax.text(5,0.05,'Semua GND disatukan. ECHO 5 V wajib melalui pembagi tegangan/level shifter.',ha='center',fontsize=9,fontweight='bold',color=RED)
    ax.set_title('Skema wiring konseptual — gunakan tabel pin untuk sambungan detail',fontsize=12,fontweight='bold',color=NAVY,pad=8)
    fig.tight_layout(); fig.savefig(FIG/'wiring-konseptual.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)


def save_range():
    fig, ax = plt.subplots(figsize=(8,3.4))
    ax.set_xlim(0,8); ax.set_ylim(0,3.3); ax.axis('off')
    # robot body and sensor
    ax.add_patch(FancyBboxPatch((0.35,0.75),1.6,1.3,boxstyle='round,pad=0.03,rounding_size=0.12',facecolor='#EAF1F5',edgecolor=NAVY,lw=2))
    ax.add_patch(Rectangle((0.05,0.92),0.3,0.28,color=INK)); ax.add_patch(Rectangle((0.05,1.58),0.3,0.28,color=INK))
    ax.text(1.15,1.4,'robot',ha='center',va='center',fontweight='bold',color=NAVY)
    ax.add_patch(Circle((2.0,1.4),0.11,color=RED)); ax.text(2.0,1.05,'sensor',ha='center',fontsize=8,color=RED)
    # beam
    ax.add_patch(Polygon([[2.1,1.4],[6.1,2.8],[6.1,0.0]],closed=True,facecolor='#DCEEF3',edgecolor='none',alpha=.8))
    ax.plot([2.1,6.05],[1.4,2.7],color=BLUE,lw=1.5); ax.plot([2.1,6.05],[1.4,0.1],color=BLUE,lw=1.5)
    ax.add_patch(Rectangle((6.1,0.0),0.28,3.0,facecolor='#F3D8D5',edgecolor=RED,lw=1.8))
    ax.text(6.62,1.5,'dinding',rotation=90,va='center',color=RED)
    ax.annotate('',xy=(5.95,1.4),xytext=(2.2,1.4),arrowprops=dict(arrowstyle='<->',color=NAVY,lw=1.4))
    ax.text(4.1,1.52,'jarak yang dibaca',ha='center',fontsize=9,color=NAVY)
    ax.text(4.1,0.52,'Sensor hanya mengamati sektor depan; sisi dan belakang tidak terdeteksi.',ha='center',fontsize=9,color=MUTED)
    ax.set_title('Prinsip sensor ultrasonic satu arah',fontsize=12,fontweight='bold',color=NAVY,pad=7)
    fig.tight_layout(); fig.savefig(FIG/'ultrasonic-depan.png',dpi=180,bbox_inches='tight',facecolor='white'); plt.close(fig)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), color); tcPr.append(shd)


def set_cell_text(cell, text, bold=False, color=INK, size=9):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(str(text)); r.bold = bold; r.font.name = 'Liberation Sans'; r.font.size = Pt(size); r.font.color.rgb = RGBColor.from_string(color.replace('#',''))
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr(); tblHeader = OxmlElement('w:tblHeader'); tblHeader.set(qn('w:val'), 'true'); trPr.append(tblHeader)


def add_page_field(paragraph):
    r = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = ' PAGE '
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    r._r.append(fldChar1); r._r.append(instrText); r._r.append(fldChar2)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.1); sec.bottom_margin = Cm(2.0); sec.left_margin = Cm(2.4); sec.right_margin = Cm(2.2)
sec.different_first_page_header_footer = True

# Page furniture
header = sec.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
rr = header.add_run('MODUL ROBOT MOBILE  |  UKM ROBOTIKA TELKOM UNIVERSITY SURABAYA')
rr.font.name='Liberation Sans'; rr.font.size=Pt(7.5); rr.font.color.rgb=RGBColor.from_string('71808A')
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run('ROBOT MOBILE ESP32  •  2026     |     '); r.font.name='Liberation Sans'; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string('71808A')
add_page_field(footer)

# Base styles
styles = doc.styles
normal = styles['Normal']; normal.font.name='Liberation Serif'; normal.font.size=Pt(10.5); normal.font.color.rgb=RGBColor.from_string('24313A')
normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.12
for stylename, size, color in [('Heading 1',16,NAVY),('Heading 2',12,BLUE),('Heading 3',10.5,RED)]:
    st=styles[stylename]; st.font.name='Liberation Sans'; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(color.replace('#',''))
    st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(4); st.paragraph_format.keep_with_next=True

def para(text='', boldlead=None, align=None, style=None):
    p=doc.add_paragraph(style=style)
    if align is not None: p.alignment=align
    if boldlead and text.startswith(boldlead):
        p.add_run(boldlead).bold=True; p.add_run(text[len(boldlead):])
    else: p.add_run(text)
    return p

def bullet(text, level=0):
    p=doc.add_paragraph(style='List Bullet' if level==0 else 'List Bullet 2')
    p.paragraph_format.space_after=Pt(2); p.add_run(text); return p

def numbered(text):
    global _number_counter
    _number_counter += 1
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(.65); p.paragraph_format.first_line_indent=Cm(-.55); p.paragraph_format.space_after=Pt(3)
    r=p.add_run(f'{_number_counter}. '); r.bold=True; r.font.color.rgb=RGBColor.from_string(BLUE.replace('#',''))
    p.add_run(text); return p

def reset_numbering():
    global _number_counter
    _number_counter=0

_number_counter=0

def heading(text, level=1):
    return doc.add_heading(text, level=level)

def callout(title, text, color='EAF1F5'):
    t=doc.add_table(rows=1, cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    c=t.cell(0,0); shade(c,color); c.text=''
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(2)
    r=p.add_run(title+'  '); r.bold=True; r.font.color.rgb=RGBColor.from_string(NAVY.replace('#',''))
    p.add_run(text)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)

def table(headers, rows, widths=None, size=8.5):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    set_repeat_table_header(t.rows[0])
    for i,h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i],h,True,'#FFFFFF',size); shade(t.rows[0].cells[i],NAVY.replace('#',''))
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            set_cell_text(cells[i],val,False,INK,size)
            if ri%2==1: shade(cells[i],'F2F5F7')
    for row in t.rows:
        trPr=row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
    if len(t.rows)<=9:
        for row in t.rows[:-1]:
            for c in row.cells:
                for pp in c.paragraphs: pp.paragraph_format.keep_with_next=True
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Cm(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t

def figure(path, caption, width=6.2):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path),width=Inches(width))
    cp=doc.add_paragraph(); cp.alignment=WD_ALIGN_PARAGRAPH.CENTER; cp.paragraph_format.space_after=Pt(8)
    rr=cp.add_run(caption); rr.italic=True; rr.font.size=Pt(8.5); rr.font.color.rgb=RGBColor.from_string(MUTED.replace('#',''))

save_architecture(); save_diff_drive(); save_wiring(); save_range()

def formula(text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(3); p.paragraph_format.space_after=Pt(6)
    r=p.add_run(text); r.bold=True; r.font.name='Cambria Math'; r.font.size=Pt(11); r.font.color.rgb=RGBColor.from_string(NAVY.replace('#',''))


# Cover
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(22)
r=p.add_run('MODUL PEMBELAJARAN'); r.bold=True; r.font.name='Liberation Serif'; r.font.size=Pt(21); r.font.color.rgb=RGBColor.from_string(NAVY.replace('#',''))
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(3)
r=p.add_run('ROBOT MOBILE'); r.bold=True; r.font.name='Liberation Serif'; r.font.size=Pt(20); r.font.color.rgb=RGBColor.from_string('111111')
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(2)
r=p.add_run('ESP32  •  L298N  •  HC-SR04  •  micro-ROS  •  ROS 2'); r.bold=True; r.font.name='Liberation Sans'; r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string(BLUE.replace('#',''))
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(15); p.paragraph_format.space_after=Pt(5)
if LOGO.exists(): p.add_run().add_picture(str(LOGO),width=Inches(3.35))
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(16)
r=p.add_run('Disusun oleh'); r.bold=True; r.font.size=Pt(12)
for line in ['UKM ROBOTIKA TELKOM UNIVERSITY SURABAYA','UNIVERSITAS TELKOM SURABAYA','TAHUN 2026']:
    pp=doc.add_paragraph(); pp.alignment=WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.space_after=Pt(4)
    rr=pp.add_run(line); rr.bold=True; rr.font.name='Liberation Serif'; rr.font.size=Pt(12)
doc.add_page_break()


import json
TOCFILE = ROOT / '.toc.json'
PAGES = json.loads(TOCFILE.read_text()) if TOCFILE.exists() else {}

def code(text):
    for line in text.strip('\n').split('\n'):
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(.5); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line); r.font.name = 'Liberation Mono'; r.font.size = Pt(9); r.font.color.rgb = RGBColor.from_string(NAVY.replace('#', ''))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

# ---------------------------------------------------------------- Kata pengantar
heading('Kata Pengantar', 1)
para('Modul ini menjadi panduan belajar dan praktik untuk anggota UKM Robotika yang baru mulai membuat robot beroda dengan ESP32. Robot yang dibahas punya empat roda yang digerakkan empat motor DC lewat satu driver L298N. Di bagian depan terpasang satu sensor jarak HC-SR04. ESP32 dihubungkan ke laptop memakai kabel USB dan berkomunikasi lewat micro-ROS, sedangkan laptop menjalankan ROS 2 Humble di Ubuntu 22.04 (WSL 2 pada Windows 11).')
para('Isinya mengikuti Panduan Implementasi Mobile Robot ESP32 + micro-ROS untuk robot 4 roda, sehingga pin, kode, dan prosedur yang dipakai di sini sama dengan panduan itu. Urutan belajarnya dari yang paling mudah dicek: pahami cara kerja gerak roda dan komponennya, rakit dan uji motor serta sensor tanpa ROS, baru jalankan micro-ROS dan program penghindar rintangan.')
para('Perhatikan bahwa firmware di repositori ini belum pernah dikompilasi dan diupload ke board fisik oleh penyusun modul. Kode firmware dan node Python mengikuti panduan acuan, dan node Python sudah diuji berjalan di ROS 2 Humble. Tetap lakukan uji bertahap seperti di Bab VI sebelum robot dijalankan di lantai.')
para('Surabaya, 2026\nUKM Robotika Telkom University Surabaya')
heading('Capaian Pembelajaran', 2)
para('Setelah mengerjakan modul ini, Anda diharapkan bisa:')
for x in [
    'Menjelaskan gerak differential drive dan menghitung perintah roda kiri dan kanan dari perintah maju dan putar.',
    'Menjelaskan fungsi ESP32, L298N, PWM, HC-SR04, ROS 2, dan micro-ROS serta hubungan antarkomponen.',
    'Merakit wiring dengan benar: ground bersama, pembagi tegangan pada ECHO, dan pengaturan jumper L298N sesuai sumber daya.',
    'Mengupload firmware, menjalankan micro-ROS Agent, dan memantau topic di ROS 2.',
    'Menjalankan program penghindar rintangan, mengujinya, dan mencatat hasilnya.',
    'Mengenali batasan robot tanpa encoder dan tanpa IMU, serta langkah pengembangan berikutnya.'
]: bullet(x)
doc.add_page_break()

# ---------------------------------------------------------------- Daftar isi
heading('Daftar Isi', 1)
toc_items = ['Kata Pengantar', 'Capaian Pembelajaran', 'BAB I. PENDAHULUAN', 'BAB II. DASAR TEORI', 'BAB III. PERANCANGAN SISTEM',
             'BAB IV. PERANGKAT KERAS DAN WIRING', 'BAB V. PERANGKAT LUNAK', 'BAB VI. KEGIATAN PRAKTIKUM',
             'BAB VII. PENGUJIAN, EVALUASI, DAN TROUBLESHOOTING', 'BAB VIII. PENGEMBANGAN LANJUTAN', 'GLOSARIUM', 'LATIHAN DAN KUNCI JAWABAN', 'DAFTAR PUSTAKA']
for label in toc_items:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    p.add_run(label.title() if label.isupper() and not label.startswith('BAB') else label); p.add_run('\t' + str(PAGES.get(label, '')))
para('Nomor halaman mengikuti edisi PDF.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB I
heading('BAB I. PENDAHULUAN', 1)
heading('1.1 Latar Belakang', 2)
para('Robot beroda terlihat sederhana: kirim perintah maju, roda berputar, robot jalan. Kenyataannya dua motor yang diberi sinyal sama hampir tidak pernah berputar sama cepat. Baterai yang mulai turun, lantai licin, atau beban yang tidak seimbang membuat robot melenceng. Karena itu kita perlu terbiasa membedakan tiga hal: apa yang diperintahkan, apa yang benar-benar terjadi, dan apa yang bisa diukur sensor.')
para('Pada robot ini, ESP32 menerima perintah gerak dari laptop dan mengubahnya menjadi sinyal arah dan PWM untuk L298N. Sensor HC-SR04 melaporkan jarak ke benda di depan. Di laptop, ROS 2 membuat program-program robot (penghindar rintangan, teleop, monitor) bisa ditulis terpisah tapi tetap saling bertukar data, dan micro-ROS adalah versi ringan dari komunikasi itu yang bisa berjalan di mikrokontroler seperti ESP32 (Macenski et al., 2022; Stadnik & Wymysłowski, 2024).')
heading('1.2 Gambaran Proyek', 2)
figure(FIG/'model-robot-4wd.png', 'Gambar 1. Model robot 4 roda (kiri) dan tata letak komponen dari atas (kanan). Sumber: panduan acuan.', 6.3)
para('Robotnya berkonfigurasi 4WD dengan dua kelompok roda: kiri dan kanan. Dua motor di sisi kiri dipasang paralel pada kanal A L298N, dan dua motor di sisi kanan paralel pada kanal B. Karena itu cukup satu modul L298N. Di bagian depan terpasang satu HC-SR04. Belum ada encoder dan belum ada IMU, sehingga motor dikendalikan open-loop: ESP32 hanya menentukan arah dan besar PWM, tanpa tahu berapa RPM yang akhirnya dicapai roda.')
table(['Komponen', 'Spesifikasi'], [
    ('Mikrokontroler', 'ESP32 DevKit V1 (logika 3,3 V)'),
    ('Driver motor', 'L298N dual H-bridge, 1 modul'),
    ('Motor', '4 motor DC gearbox 3–6 V (1:48), roda karet tanpa roda kastor'),
    ('Sensor', 'HC-SR04 di depan, ECHO lewat pembagi tegangan'),
    ('Daya', 'Baterai Li-Ion pack 2S atau 3S (konektor JST)'),
    ('Komputer', 'Windows 11 + WSL 2 (Ubuntu 22.04), ROS 2 Humble'),
    ('Komunikasi', 'micro-ROS lewat USB Serial 115200 baud')], [4.0, 12.0])
heading('1.3 Tujuan dan Batasan', 2)
for x in [
    'Memahami jalur perintah dari program di laptop sampai motor, dan jalur data jarak kembali ke laptop.',
    'Mampu merakit, menguji, dan menjalankan robot secara bertahap dan aman.',
    'Memahami kenapa PWM tanpa encoder bukan kendali kecepatan.',
    'Mengenali apa yang belum ada (IMU, encoder, pengaman jarak di firmware) dan bagaimana menambahkannya.'
]: bullet(x)
callout('Batasan versi ini', 'Satu sensor depan tidak melihat samping dan belakang. Keputusan menghindar rintangan dibuat di laptop (node Python), bukan di ESP32, jadi robot hanya terlindungi selama laptop dan kabel USB bekerja. Firmware menghentikan motor otomatis bila tidak ada perintah selama 500 ms. Bagian pengembangan lanjutan (Bab VIII) membahas cara menambah pengaman lokal.')
heading('1.4 Prasyarat', 2)
para('Anda sebaiknya paham tegangan dan arus DC, logika digital, pemrograman C/C++ dan Python dasar, serta terminal Linux. Perangkat lunak yang dibutuhkan: Windows 11 dengan WSL 2 dan Ubuntu 22.04, ROS 2 Humble, micro-ROS Agent, Arduino IDE atau Arduino CLI dengan library micro_ros_arduino v2.0.7-humble, dan usbipd-win. Rincian ada di Bab V dan dokumen persyaratan sistem.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB II
heading('BAB II. DASAR TEORI', 1)
heading('2.1 Robot Differential Drive', 2)
para('Pada differential drive (pada robot empat roda sering disebut skid-steer), robot tidak punya setir. Arah gerak ditentukan dari selisih kecepatan sisi kiri dan kanan. Kalau kedua sisi sama cepat, robot lurus. Kalau sisi kanan lebih cepat, robot membelok ke kiri. Kalau satu sisi maju dan sisi lain mundur sama cepat, robot berputar di tempat. Dua roda di satu sisi selalu diberi perintah yang sama, jadi untuk perhitungan cukup dianggap dua "roda": kiri dan kanan.')
figure(FIG/'kinematika-differential-drive.png', 'Gambar 2. Sumbu robot (x ke depan, y ke kiri) dan kecepatan sisi kiri vL dan kanan vR.', 5.4)
para('Model fisik standarnya: bila v adalah kecepatan maju (m/s), ω kecepatan putar (rad/s, positif berarti ke kiri), dan B jarak antara sisi kiri dan kanan roda, kecepatan tiap sisi adalah')
formula('vL = v − ω·B/2          vR = v + ω·B/2')
para('Firmware robot ini memakai bentuk yang lebih sederhana. Perintah lin dan ang dianggap sudah ternormalisasi antara −1 dan 1, dan langsung digabung tanpa memakai B:')
formula('vL = lin − ang          vR = lin + ang')
para('Artinya angka di /cmd_vel pada robot ini bukan m/s dan rad/s, melainkan "seberapa besar dorongan" tiap sisi. Pendekatan ini cukup untuk robot tanpa encoder, karena kecepatan fisiknya memang tidak bisa dipastikan. Pada robot sungguhan, roda juga sedikit tergelincir saat membelok, dan motor tidak persis sama, sehingga gerak aktual berbeda dari perhitungan (Ferreira et al., 2023).')
callout('Contoh', 'Pada keadaan rintangan, node mengirim lin = −0,5 dan ang = 0,2. Maka vL = −0,5 − 0,2 = −0,7 dan vR = −0,5 + 0,2 = −0,3. Kedua sisi mundur, tetapi sisi kiri lebih cepat mundur daripada kanan, sehingga robot mundur sambil membelok ke kiri.', 'EAF1F5')
heading('2.2 Motor DC, L298N, dan PWM', 2)
para('Motor DC berputar ke satu arah bila terminalnya diberi tegangan dengan polaritas tertentu, dan ke arah sebaliknya bila polaritasnya dibalik. Rangkaian yang bisa membalik polaritas itu disebut H-bridge, dan L298N berisi dua H-bridge (kanal A dan B). Pada robot ini satu kanal memegang dua motor yang dipasang paralel, sehingga dua roda di satu sisi selalu berputar bersama.')
para('ESP32 tidak mengalirkan arus motor. Ia hanya mengirim sinyal logika 3,3 V, dan L298N yang menyalurkan daya dari baterai. Tiap kanal butuh tiga sinyal: dua pin arah (IN) dan satu pin enable (EN) yang diberi PWM.')
table(['IN1', 'IN2', 'EN (PWM)', 'Hasil pada motor'], [
    ('HIGH', 'LOW', 'PWM', 'Berputar satu arah, daya mengikuti duty cycle.'),
    ('LOW', 'HIGH', 'PWM', 'Berputar ke arah sebaliknya.'),
    ('LOW', 'LOW', 'apa saja', 'Motor dilepas dan berhenti perlahan (coast).'),
    ('HIGH', 'HIGH', 'apa saja', 'Kedua terminal motor di level yang sama, motor mengerem.')], [1.6, 1.6, 2.8, 10.0])
para('Besar daya diatur dengan PWM (pulse-width modulation): pin EN dinyalakan dan dimatikan sangat cepat, dan duty cycle adalah persentase waktu pin menyala dalam satu siklus. Firmware memakai 1 kHz dengan resolusi 8 bit, jadi duty bernilai 0 sampai 255. Duty 255 berarti daya penuh, duty 128 sekitar setengahnya.')
callout('PWM bukan RPM', 'Duty 50% tidak membuat motor berputar setengah dari kecepatan maksimum. Motor DC baru mulai berputar setelah duty melewati ambang tertentu (dead zone) karena harus melawan gesekan gearbox, dan di atas ambang itu kecepatannya masih berubah oleh beban, tegangan baterai, dan permukaan. Firmware menangani ini dengan V_MIN = 80: perintah terkecil yang lolos dead zone langsung mendapat duty 80, dan perintah penuh mendapat V_MAX = 200.', 'FFF1DF')
heading('2.3 Open-loop dan Closed-loop', 2)
para('Kendali open-loop memberi perintah tanpa mengecek hasilnya. Closed-loop mengukur hasil, membandingkannya dengan target, lalu mengoreksi selisihnya. PID adalah salah satu cara menghitung koreksi itu. Agar PID kecepatan bisa jalan, harus ada sensor kecepatan roda, biasanya encoder. Robot ini belum punya encoder, jadi penghindar rintangannya berjalan sebagai kendali umpan balik tingkat tinggi: node membaca jarak lalu memilih perintah, tetapi kecepatan roda sendiri tidak diukur.')
heading('2.4 Sensor Ultrasonic HC-SR04', 2)
figure(FIG/'ultrasonic-depan.png', 'Gambar 3. Sensor depan hanya melihat sektor sempit di depan robot.', 5.6)
para('HC-SR04 punya dua pin kendali. ESP32 memberi pulsa sekitar 10 µs ke TRIG, sensor memancarkan gelombang ultrasonik, lalu pin ECHO tetap HIGH selama sensor menunggu pantulan. Lama ECHO HIGH adalah waktu pulang-pergi gelombang.')
formula('d = c × Δt / 2')
para('c adalah kecepatan suara (sekitar 343 m/s = 0,034 cm/µs) dan Δt adalah lama ECHO HIGH. Dibagi dua karena gelombang menempuh jarak itu dua kali, pergi dan pulang. Itulah rumus di firmware: jarak_cm = t × 0,034 / 2. Contoh: Δt = 1,47 ms memberi jarak ≈ 25 cm, tepat batas aman. Bila tidak ada pantulan dalam 30 ms, pulseIn menyerah dan firmware melaporkan −1, sedangkan 30 ms setara jarak maksimum sekitar 5 meter.')
para('Hasil sensor tidak selalu akurat. Permukaan miring memantulkan suara ke arah lain sehingga benda tampak jauh atau tidak terdeteksi, dan bahan lunak seperti kain menyerap suara. Sensor tunggal juga hanya melihat sektor sempit di depan. Penelitian robot anti-tabrak berbasis ultrasonic menunjukkan pendekatan ini berguna (Yanmida et al., 2023), tetapi tingkat keberhasilannya bergantung pada robot, benda, dan ruangan, sehingga harus diuji ulang di robot Anda.')
heading('2.5 ROS 2 dan micro-ROS', 2)
para('ROS 2 memecah program robot menjadi node yang berkomunikasi lewat topic. Satu node menerbitkan pesan (publisher), node lain berlangganan (subscriber). Robot ini memakai dua topic:')
table(['Topic', 'Tipe', 'Arah', 'Isi'], [
    ('/ultrasonic_distance', 'std_msgs/Float32', 'ESP32 → laptop', 'Jarak depan dalam cm, 10 kali per detik. −1 bila tidak ada echo.'),
    ('/cmd_vel', 'geometry_msgs/Twist', 'laptop → ESP32', 'linear.x (maju/mundur) dan angular.z (putar), skala −1..1.')], [3.6, 3.6, 3.0, 5.8])
para('ESP32 terlalu kecil untuk menjalankan ROS 2 penuh, sehingga dipakai micro-ROS. ESP32 menjalankan client, dan micro-ROS Agent di laptop meneruskan pesannya ke jaringan ROS 2. Pada modul ini transport-nya USB Serial 115200 baud, bukan Wi-Fi, sehingga komunikasi lebih sederhana dan lebih stabil. Karena memori ESP32 kecil dan tugasnya bergantian, penjadwalan callback dan latensi ikut menentukan responsivitas robot (Wang et al., 2024).')
doc.add_page_break()

# ---------------------------------------------------------------- BAB III
heading('BAB III. PERANCANGAN SISTEM', 1)
heading('3.1 Arsitektur dan Alur Data', 2)
figure(FIG/'arsitektur-sistem.png', 'Gambar 4. Aliran perintah dan data sensor.', 6.2)
para('Alur satu siklus kerja:')
reset_numbering()
for x in [
    'HC-SR04 mengukur jarak depan, dan ESP32 membacanya setiap 100 ms (10 Hz).',
    'ESP32 menerbitkan jarak ke /ultrasonic_distance (Float32, cm).',
    'Node obstacle_avoider.py menerima jarak itu. Jika jaraknya di bawah 25 cm, ia memerintahkan mundur sambil belok kiri. Selain itu ia memerintahkan maju.',
    'Node menerbitkan perintah ke /cmd_vel (Twist).',
    'ESP32 menerima Twist, menghitung vL = lin − ang dan vR = lin + ang, lalu mengubahnya menjadi PWM dan arah untuk L298N.',
    'L298N menggerakkan dua roda kiri lewat OUT1/OUT2 dan dua roda kanan lewat OUT3/OUT4.']: numbered(x)
para('Pembagian ini memisahkan keputusan (di laptop, mudah diubah dan dilihat lognya) dari pengendalian pin hardware (di ESP32). Konsekuensinya, kualitas respons bergantung pada kabel USB dan laptop. Karena itu firmware punya watchdog: bila tidak ada perintah selama 500 ms, motor dihentikan sendiri.')
heading('3.2 Dari Perintah Twist ke PWM Motor', 2)
para('Di firmware, fungsi cmdCB dan toPWM bekerja seperti ini:')
reset_numbering()
for x in [
    'vL = lin − ang dan vR = lin + ang, masing-masing dipotong ke rentang −1 sampai 1.',
    'Tanda nilai menentukan arah: nilai ≥ 0 berarti maju (IN1/IN3 HIGH, IN2/IN4 LOW), nilai negatif berarti mundur.',
    'Besar nilai |v| diubah menjadi PWM. Jika |v| < 0,05 (DEAD), PWM = 0. Selain itu |v| dipetakan dari 0,05–1 ke V_MIN–V_MAX, yaitu 80–200.',
    'lastCmdTime dicatat. Jika loop() mendapati sudah lebih dari 500 ms sejak perintah terakhir, motorStop() dipanggil.']: numbered(x)
table(['lin', 'ang', 'vL', 'vR', 'PWM kiri', 'PWM kanan', 'Gerak'], [
    ('0,4', '0', '0,4', '0,4', '124', '124', 'Maju lurus (keadaan bebas)'),
    ('−0,5', '0,2', '−0,7', '−0,3', '162', '111', 'Mundur sambil belok kiri (rintangan)'),
    ('0', '0,5', '−0,5', '0,5', '136', '136', 'Putar kiri di tempat'),
    ('0,06', '0', '0,06', '0,06', '81', '81', 'Mendekati dead zone, PWM nyaris V_MIN')], [1.3, 1.3, 1.3, 1.3, 2.1, 2.4, 6.3], size=8.2)
para('Pemetaan PWM memakai fungsi map() Arduino yang berhitung bilangan bulat, jadi hasil dibulatkan ke bawah. Misalnya |v| = 0,7: (700 − 50) × (200 − 80) / (1000 − 50) + 80 = 162.')
callout('Skala baterai dan V_MAX', 'Motor 6 V dengan baterai 2S (8,4 V penuh) aman dengan V_MAX = 200: tegangan rata-rata sekitar 8,4 × 200/255 ≈ 6,6 V sebelum dikurangi jatuh tegangan L298N. Dengan baterai 3S (12,6 V penuh), turunkan V_MAX menjadi 130–150 (12,6 × 140/255 ≈ 6,9 V), supaya motor tidak kelebihan tegangan dan panas.')
heading('3.3 Logika Penghindar Rintangan', 2)
table(['Jarak terbaca', 'Perintah node', 'Gerak robot'], [
    ('−1 (tidak ada echo)', 'Twist nol', 'Berhenti, node menulis peringatan "Sensor timeout".'),
    ('< 25 cm', 'linear.x = −0,5, angular.z = 0,2', 'Mundur sambil belok kiri.'),
    ('≥ 25 cm', 'linear.x = 0,4', 'Maju lurus.')], [4.0, 5.6, 6.4])
para('Ambang 25 cm bisa diubah tanpa mengedit kode, lewat parameter jarak_aman_cm (misalnya saat menjalankan node: --ros-args -p jarak_aman_cm:=30.0). Angka 25 cm hanya titik awal. Jarak aman sebenarnya bergantung pada kecepatan, bobot robot, dan waktu respons, jadi ukur jarak berhenti di robot Anda dan tambahkan margin.')
heading('3.4 Keselamatan', 2)
for x in [
    'Watchdog 500 ms: motor mati bila perintah berhenti datang (laptop mati, kabel lepas, node dihentikan).',
    'Node mengirim Twist nol ketika keluar (Ctrl+C) agar robot berhenti.',
    'Firmware belum punya pengaman jarak sendiri. Bila node di laptop tidak berjalan tetapi publisher lain mengirim "maju", robot akan menabrak.',
    'Hanya sisi depan terpantau. Mundur ke arah belakang yang tidak terpantau tetap mungkin.',
    'pulseIn menunggu echo hingga 30 ms dan menahan loop selama itu, sehingga respons motor bisa tertunda singkat.',
    'Selama uji awal, angkat roda, siapkan saklar ON/OFF baterai yang mudah dijangkau, dan jangan biarkan robot berjalan tanpa diawasi.']: bullet(x)
doc.add_page_break()

# ---------------------------------------------------------------- BAB IV
heading('BAB IV. PERANGKAT KERAS DAN WIRING', 1)
heading('4.1 Daftar Komponen', 2)
table(['No', 'Komponen', 'Jumlah', 'Keterangan'], [
    ('1', 'ESP32 DevKit V1', '1', '38-pin atau 30-pin, logika 3,3 V.'),
    ('2', 'Driver L298N', '1', 'Dual H-bridge, maksimum 2 A per kanal.'),
    ('3', 'Motor DC + gearbox', '4', 'Motor kuning 3–6 V (1:48): 2 kiri, 2 kanan.'),
    ('4', 'Roda karet', '4', 'Terpasang langsung pada motor, tanpa roda kastor.'),
    ('5', 'HC-SR04', '1', 'Dipasang di depan chassis.'),
    ('6', 'Resistor 1 kΩ dan 2 kΩ + breadboard mini', '1 set', 'Pembagi tegangan ECHO.'),
    ('7', 'Baterai Li-Ion pack (JST)', '1', 'Pengganti 4×AA. Ukur tegangannya dulu.'),
    ('8', 'Chassis 4 roda', '1', 'Dudukan semua komponen.'),
    ('9', 'Kabel jumper, kabel USB Micro-B, saklar ON/OFF', 'secukupnya', 'Saklar dipasang pada kabel + baterai.')], [1.0, 5.6, 2.0, 7.4], size=8.3)
callout('Ukur baterai sebelum menyambung', '2S Li-Ion (7,4 V nominal, 8,4 V penuh) ideal untuk motor 6 V dengan V_MAX 170–200. 3S Li-Ion (11,1 V nominal, 12,6 V penuh) mewajibkan V_MAX turun ke 130–150 di kode. Baterai 3S juga melewati atau mendekati batas masukan regulator onboard L298N, jadi untuk mode tanpa USB gunakan buck converter 5 V (lihat 4.6).', 'FFF1DF')
heading('4.2 Skema Wiring', 2)
figure(FIG/'wiring-referensi.png', 'Gambar 5. Skema wiring Mode 1 (USB Serial): JP1, ENA, dan ENB dilepas. Sumber: panduan acuan.', 6.4)
heading('4.3 ESP32 ke L298N', 2)
table(['Pin L298N', 'Pin ESP32', 'Fungsi'], [
    ('ENA', 'GPIO 25', 'PWM kecepatan 2 motor kiri (lepas jumper ENA).'),
    ('IN1', 'GPIO 18', 'Arah motor kiri, bit A.'),
    ('IN2', 'GPIO 19', 'Arah motor kiri, bit B.'),
    ('ENB', 'GPIO 26', 'PWM kecepatan 2 motor kanan (lepas jumper ENB).'),
    ('IN3', 'GPIO 21', 'Arah motor kanan, bit A.'),
    ('IN4', 'GPIO 22', 'Arah motor kanan, bit B.')], [3.0, 3.2, 9.8])
para('Jumper ENA dan ENB harus dilepas. Kalau dibiarkan, pin enable terhubung ke 5 V sehingga PWM dari ESP32 tidak berpengaruh dan motor hanya bisa berputar penuh.')
heading('4.4 L298N ke Empat Motor', 2)
table(['Terminal L298N', 'Motor', 'Keterangan'], [
    ('OUT1, OUT2 (kanal A)', 'Kiri depan + kiri belakang', 'Paralel: kabel + ke +, − ke −. Kedua roda harus berputar searah saat maju.'),
    ('OUT3, OUT4 (kanal B)', 'Kanan depan + kanan belakang', 'Paralel dengan aturan yang sama.')], [4.0, 4.6, 7.4])
para('Dua motor paralel pada satu kanal berarti arus kanal dijumlahkan. Panduan acuan memperkirakan arus beban sekitar 250–350 mA per motor, jadi sekitar 0,5–0,7 A per kanal, di bawah batas 2 A. Itu arus saat berjalan. Arus saat roda tertahan (stall) bisa beberapa kali lipat, jadi ukur sendiri pada motor Anda. Jika satu roda berputar berlawanan dengan pasangannya, tukar dua kabel motor itu saja. Jangan menukar kabel pasangannya.')
heading('4.5 HC-SR04 ke ESP32', 2)
table(['Pin HC-SR04', 'Koneksi ke ESP32'], [
    ('VCC', 'Pin 5V / VIN ESP32'),
    ('GND', 'GND ESP32'),
    ('TRIG', 'GPIO 32, langsung'),
    ('ECHO', 'Lewat pembagi tegangan ke GPIO 35')], [4.0, 12.0])
code('''
ECHO (5 V) ──[ R1 = 1 kΩ ]──┬──► GPIO 35 (3,3 V aman)
                            │
                      [ R2 = 2 kΩ ]
                            │
                           GND
''')
para('Sinyal ECHO bertegangan 5 V sedangkan GPIO ESP32 hanya tahan 3,3 V. Pembagi ini menurunkan tegangan menjadi 5 × 2/(1+2) ≈ 3,3 V. GPIO 35 adalah pin input-only, jadi cocok untuk menerima ECHO dan tidak boleh dipakai sebagai output.')
heading('4.6 Catu Daya', 2)
heading('Mode 1: kabel USB tercolok ke laptop (dipakai untuk micro-ROS Serial)', 3)
reset_numbering()
for x in ['Lepas jumper JP1 (5V Enable) pada L298N, selain jumper ENA dan ENB.',
          'Kabel merah (+) baterai ke terminal +12V / VM pada L298N, sebaiknya lewat saklar ON/OFF.',
          'Kabel hitam (−) baterai ke terminal GND L298N.',
          'Satukan GND L298N, GND ESP32, dan GND HC-SR04 (ground bersama wajib).',
          'Sambungkan pin 5V L298N ke pin 5V / VIN ESP32. Saat USB tercolok, laptop menyuplai 5 V untuk ESP32, logika L298N, dan HC-SR04.']: numbered(x)
callout('Peringatan', 'Jangan pasang jumper JP1 bersamaan dengan menghubungkan pin 5V L298N ke 5V ESP32 saat USB tercolok. Itu mengadu dua sumber 5 V secara paralel dan bisa merusak regulator L298N atau port USB laptop.', 'FDE8E8')
heading('Mode 2: robot berjalan tanpa kabel USB', 3)
para('Mode ini butuh transport yang tidak lewat USB, misalnya firmware Wi-Fi UDP (varian lanjutan di Bab VIII). Dua opsi catu daya:')
for x in ['Opsi paling aman: step-down buck converter 5 V (LM2596 atau MP1584). Cabangkan baterai ke VM/GND L298N dan ke input buck. Keluaran 5 V buck masuk ke 5V/VIN ESP32, pin 5V L298N (JP1 tetap dilepas), dan VCC HC-SR04.',
          'Tanpa buck converter, khusus baterai 2S: pasang jumper JP1 agar regulator onboard 78M05 menghasilkan 5 V pada pin 5V L298N, lalu hubungkan pin itu ke 5V/VIN ESP32 dan VCC HC-SR04. Regulator ini punya batas tegangan masukan, jadi pada baterai 3S gunakan buck converter.',
          'Cabut kabel dari pin 5V L298N ke ESP32 setiap kali akan mencolok USB ke laptop untuk upload.']: bullet(x)
callout('Sebelum daya motor dinyalakan', 'Angkat roda dari lantai. Pastikan polaritas baterai benar, tidak ada GPIO yang menerima 5 V, jumper ENA/ENB sudah dilepas, dan ground sudah menyatu (cek kontinuitas dengan multimeter). Mulai dari PWM rendah.', 'FFF1DF')
doc.add_page_break()

# ---------------------------------------------------------------- BAB V
heading('BAB V. PERANGKAT LUNAK', 1)
heading('5.1 Instalasi', 2)
para('Prasyarat: Windows 11 dengan WSL 2, Ubuntu 22.04 sebagai distro, ROS 2 Humble Desktop di /opt/ros/humble, micro-ros-agent (dibangun dari source di ~/microros_ws), Arduino IDE atau Arduino CLI di Windows, dan library micro_ros_arduino v2.0.7-humble. Verifikasi instalasi di PowerShell Windows:')
code('''
wsl -d Ubuntu-22.04 -- bash -lc "ros2 --version"
wsl -d Ubuntu-22.04 -- micro-ros-agent --help
arduino-cli version
arduino-cli lib list | Select-String micro_ros
''')
para('Agar USB ESP32 bisa dipakai di WSL 2, pasang usbipd-win:')
code('winget install --exact dorssel.usbipd-win')
heading('5.2 Isi Repositori', 2)
table(['Lokasi', 'Isi'], [
    ('firmware/robot_test/robot_test.ino', 'Kode 5.2: uji empat motor dan sensor tanpa ROS.'),
    ('firmware/mobile_robot_ros/mobile_robot_ros.ino', 'Kode 6.1: firmware micro-ROS USB Serial.'),
    ('src/ultrasonic_mobile_robot/', 'Kode 7.1: package ROS 2 berisi obstacle_avoider.py.'),
    ('firmware/lanjutan/esp32_robot/', 'Firmware varian lanjutan (Wi-Fi, 2 L298N, IMU). Bab VIII.'),
    ('src/even_robot_description/', 'Simulasi Gazebo dan URDF (lanjutan). Bab VIII.')], [7.6, 8.4])
heading('5.3 Firmware micro-ROS (Kode 6.1)', 2)
para('Firmware menerbitkan /ultrasonic_distance (Float32, cm) setiap 100 ms dan berlangganan /cmd_vel (Twist). Bagian-bagian pentingnya:')
for x in [
    'pwmInit dan pwmWriteMotors punya dua cabang sehingga kompatibel dengan ESP32 Arduino Core 2.x (ledcSetup) dan 3.x (ledcAttach).',
    'toPWM mengubah |v| menjadi PWM antara V_MIN dan V_MAX, dengan DEAD = 0,05.',
    'readDist menghitung jarak = t × 0,034 / 2 dan mengembalikan −1 bila tidak ada echo dalam 30 ms.',
    'cmdCB melakukan mixing vL = lin − ang, vR = lin + ang.',
    'loop memanggil motorStop bila tidak ada perintah selama 500 ms, lalu menjalankan executor micro-ROS.',
    'errLoop: bila inisialisasi micro-ROS gagal, motor dihentikan dan LED di GPIO 2 berkedip cepat. Itu tanda koneksi ke Agent gagal.']: bullet(x)
heading('5.4 Upload Firmware', 2)
heading('Lewat Arduino IDE', 3)
reset_numbering()
for x in ['Buka firmware/mobile_robot_ros/mobile_robot_ros.ino.',
          'Tools → Board → esp32 → ESP32 Dev Module.',
          'Tools → Partition Scheme → Huge APP (3MB No OTA/1MB SPIFFS).',
          'Tools → Port → port COM ESP32 (cek di Device Manager).',
          'Klik Upload sampai muncul "Done uploading".']: numbered(x)
heading('Lewat Arduino CLI', 3)
code('''
$FQBN = "esp32:esp32:esp32:PartitionScheme=huge_app"
$PORT = "COM3"    # sesuaikan dengan port ESP32 Anda
arduino-cli compile --fqbn $FQBN firmware\\mobile_robot_ros
arduino-cli upload  --fqbn $FQBN --port $PORT firmware\\mobile_robot_ros
''')
para('Partition Scheme Huge APP penting karena library micro-ROS besar. Tanpa pengaturan ini sketch bisa gagal dikompilasi atau ESP32 tidak mau terhubung ke Agent.')
heading('5.5 Node Penghindar Rintangan (Kode 7.1)', 2)
para('Package src/ultrasonic_mobile_robot berisi node obstacle_avoider. Ia berlangganan /ultrasonic_distance dan menerbitkan /cmd_vel sesuai logika di subbab 3.3. Build dan jalankan di WSL:')
code('''
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --packages-select ultrasonic_mobile_robot
source install/setup.bash
ros2 run ultrasonic_mobile_robot obstacle_avoider
''')
para('Keluaran normal berupa baris seperti "Bebas @ 88.7 cm - maju" dan "Rintangan @ 22.7 cm - mundur+belok". Node ini sudah diuji di ROS 2 Humble: jarak 88,7 menghasilkan linear.x 0,4, dan jarak 22,7 menghasilkan linear.x −0,5 dengan angular.z 0,2.')
heading('5.6 Menjalankan Sistem', 2)
para('Gunakan empat terminal. Terminal 1 menjalankan Agent, terminal 2 penghindar rintangan, terminal 3 teleop manual (opsional), dan terminal 4 monitor topic.')
heading('Langkah 0: teruskan USB ESP32 ke WSL 2', 3)
code('''
# PowerShell sebagai Administrator
usbipd list
usbipd bind --busid 1-4        # ganti 1-4 dengan BUSID ESP32 Anda
usbipd attach --wsl --busid 1-4

# verifikasi di WSL
ls /dev/ttyUSB*                # contoh: /dev/ttyUSB0
''')
heading('Langkah 1: micro-ROS Agent', 3)
code('''
source /opt/ros/humble/setup.bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
''')
para('Setelah Agent berjalan, tekan tombol EN/RST pada ESP32 sampai Agent menampilkan "session established". Urutannya penting: Agent harus jalan lebih dulu, baru ESP32 di-reset.')
heading('Langkah 2: penghindar rintangan', 3)
code('ros2 run ultrasonic_mobile_robot obstacle_avoider')
heading('Langkah 3 (opsional): teleop keyboard', 3)
code('ros2 run teleop_twist_keyboard teleop_twist_keyboard')
para('Tombol: i / , untuk maju / mundur, j / l untuk putar kiri / kanan, k untuk berhenti. Matikan node obstacle_avoider lebih dulu supaya dua sumber tidak berebut mengirim /cmd_vel. Catatan: teleop_twist_keyboard memakai skala m/s dan rad/s (mulai 0,5 dan 1,0), sedangkan firmware memotong nilai ke −1..1, jadi turunkan kecepatan dengan tombol z/x bila robot terlalu kencang.')
heading('Langkah 4: monitor topic', 3)
code('''
ros2 node list
ros2 topic list
ros2 topic echo /ultrasonic_distance
ros2 topic echo /cmd_vel
''')
doc.add_page_break()

# ---------------------------------------------------------------- BAB VI
heading('BAB VI. KEGIATAN PRAKTIKUM', 1)
heading('Praktikum 1 — Uji Motor dan Sensor Tanpa ROS', 2)
para('Tujuan: memastikan wiring benar sebelum ROS ikut campur. Ini langkah yang paling menghemat waktu.')
para('Alat: robot terwiring (Bab IV), kabel USB, Arduino IDE.')
reset_numbering()
for x in ['Angkat robot sehingga keempat roda tidak menyentuh meja.',
          'Upload firmware/robot_test/robot_test.ino. Buka Serial Monitor 115200 baud.',
          'Hubungkan baterai motor. Amati urutan: maju, mundur, putar kiri, putar kanan.',
          'Saat "MAJU", keempat roda harus berputar maju serentak. Jika ada satu roda terbalik, tukar dua kabel motor itu.',
          'Saat "PUTAR KIRI", sisi kiri harus mundur dan sisi kanan maju.',
          'Letakkan tangan di depan sensor, catat jarak yang tercetak (cm) pada beberapa jarak, bandingkan dengan penggaris.']: numbered(x)
table(['Uji', 'Hasil yang diharapkan', 'Hasil Anda'], [('4 roda maju serentak', 'Ya', ''), ('Putar kiri benar', 'Kiri mundur, kanan maju', ''), ('Jarak 10 cm / 30 cm / 60 cm terbaca', 'Selisih kecil dengan penggaris', ''), ('PWM terkecil yang memutar motor', 'Catat untuk V_MIN', '')], [5.4, 5.6, 5.0])

heading('Praktikum 2 — Menjalankan micro-ROS', 2)
para('Tujuan: menyambungkan ESP32 ke ROS 2 dan melihat jarak sebagai topic.')
reset_numbering()
for x in ['Upload mobile_robot_ros.ino dengan Partition Scheme Huge APP.',
          'Teruskan USB ke WSL (usbipd attach) dan jalankan micro-ROS Agent mode serial.',
          'Tekan EN/RST pada ESP32 dan tunggu "session established".',
          'Jalankan ros2 topic list. Pastikan /ultrasonic_distance dan /cmd_vel muncul.',
          'Jalankan ros2 topic echo /ultrasonic_distance. Gerakkan tangan di depan sensor dan catat perubahan nilai.',
          'Kirim perintah manual: ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.4}}" -r 10. Hentikan dengan Ctrl+C dan ukur berapa lama motor berhenti (seharusnya sekitar 0,5 detik).']: numbered(x)

heading('Praktikum 3 — Penghindar Rintangan', 2)
para('Tujuan: melihat robot memutuskan sendiri antara maju dan menghindar.')
reset_numbering()
for x in ['Jalankan Agent dan obstacle_avoider (dengan roda masih terangkat).',
          'Perhatikan log node. Dekatkan tangan sampai tertulis "Rintangan @ ... cm". Roda kiri dan kanan harus mundur dengan roda kiri lebih cepat.',
          'Jauhkan tangan. Log berubah menjadi "Bebas" dan robot kembali maju.',
          'Tutup sensor dengan kain atau miringkan penghalang sampai tertulis "Sensor timeout". Robot harus berhenti.',
          'Letakkan robot di lantai dengan ruang cukup dan arahkan ke dinding. Catat jarak saat robot mulai mundur dan jarak minimum yang dicapai.',
          'Ubah ambang: ros2 run ultrasonic_mobile_robot obstacle_avoider --ros-args -p jarak_aman_cm:=35.0. Ulangi uji dan bandingkan.']: numbered(x)
table(['Percobaan', 'Jarak mulai mundur (cm)', 'Jarak terdekat (cm)', 'Catatan'], [('Ambang 25 cm', '', '', ''), ('Ambang 35 cm', '', '', ''), ('Penghalang miring', '', '', '')], [3.6, 4.2, 3.8, 4.4])

heading('Praktikum 4 — Teleop dan Watchdog', 2)
reset_numbering()
for x in ['Matikan obstacle_avoider. Jalankan teleop_twist_keyboard.',
          'Gerakkan robot maju, mundur, dan putar dengan kecepatan rendah.',
          'Lepas kabel USB saat robot bergerak (roda terangkat). Motor harus berhenti sekitar 0,5 detik kemudian.',
          'Catat waktu henti sebenarnya dan bandingkan dengan 500 ms.']: numbered(x)
heading('Lembar Pencatatan Hardware', 3)
table(['Parameter', 'Nilai / hasil'], [
    ('Tegangan baterai (2S/3S) dan V_MAX yang dipakai', ''), ('PWM terkecil yang memutar tiap motor', ''), ('Arah putar tiap motor benar?', ''),
    ('Jarak terbaca vs penggaris (10/30/60 cm)', ''), ('Jarak robot mulai mundur', ''), ('Waktu motor berhenti saat USB dilepas (ms)', '')], [8.0, 8.0])
doc.add_page_break()

# ---------------------------------------------------------------- BAB VII
heading('BAB VII. PENGUJIAN, EVALUASI, DAN TROUBLESHOOTING', 1)
heading('7.1 Matriks Uji', 2)
table(['ID', 'Skenario', 'Hasil yang diharapkan', 'Status / catatan'], [
    ('T1', 'Perintah berhenti datang (USB dilepas / node dihentikan)', 'Motor berhenti dalam sekitar 500 ms.', ''),
    ('T2', 'Jarak ≥ 25 cm', 'Robot maju lurus (lin 0,4).', ''),
    ('T3', 'Jarak < 25 cm', 'Mundur sambil belok kiri.', ''),
    ('T4', 'Sensor tidak menerima echo (−1)', 'Robot berhenti, node menulis peringatan.', ''),
    ('T5', 'Keempat roda saat maju', 'Semua berputar maju serentak.', ''),
    ('T6', 'Baterai mulai turun', 'Motor melemah; catat tegangan saat mulai bermasalah.', ''),
    ('T7', 'Benda di belakang saat mundur', 'Tidak terdeteksi. Catat sebagai batasan.', '')], [1.1, 5.4, 6.0, 3.5])
heading('7.2 Besaran yang Dicatat', 2)
for x in ['Jarak sensor saat robot mulai menghindar.',
          'Jarak minimum ke penghalang selama uji (seberapa dekat robot sempat mendekat).',
          'Selang waktu dari perintah berhenti sampai motor benar-benar diam.',
          'Kesalahan jarak sensor terhadap penggaris pada beberapa jarak dan sudut penghalang.',
          'Tegangan baterai saat uji dan kapan motor mulai melemah.']: bullet(x)
para('Ulangi tiap uji minimal lima kali. Satu hasil bagus belum membuktikan apa-apa. Efektivitas ultrasonic dipengaruhi material dan bentuk target, sehingga hasil penelitian lain tidak otomatis berlaku untuk robot Anda (Yanmida et al., 2023).')
heading('7.3 Troubleshooting', 2)
heading('ESP32 tidak terdeteksi di WSL 2', 3)
table(['Gejala', 'Solusi'], [
    ('ls /dev/ttyUSB* kosong', 'Jalankan usbipd attach --wsl --busid <ID> di PowerShell Administrator.'),
    ('permission denied: /dev/ttyUSB0', 'sudo usermod -aG dialout $USER, lalu restart WSL (wsl --shutdown).'),
    ('Agent tidak terhubung setelah reset', 'Pastikan Partition Scheme Huge APP saat upload, dan jalankan Agent lebih dulu sebelum reset ESP32. LED GPIO 2 berkedip cepat berarti inisialisasi micro-ROS gagal.')], [5.4, 10.6])
heading('Masalah motor dan baterai', 3)
table(['Gejala', 'Solusi'], [
    ('Motor tidak bergerak sama sekali', 'Ukur tegangan pada VM L298N, pastikan jumper ENA/ENB dilepas, dan ground bersama tersambung.'),
    ('Satu roda berputar terbalik', 'Tukar dua kabel motor yang berlawanan arah saja.'),
    ('Motor lemah saat baterai turun', 'Naikkan sedikit V_MIN (misalnya 90–100) atau isi ulang baterai.'),
    ('Motor terlalu cepat atau panas', 'Turunkan V_MAX ke 130–150, terutama pada baterai 3S.'),
    ('Robot belok kiri padahal harusnya kanan', 'Tukar kabel sisi kiri (OUT1/OUT2) dengan sisi kanan (OUT3/OUT4), atau periksa IN1 sampai IN4.')], [5.4, 10.6])
heading('Build dan lingkungan ROS 2', 3)
table(['Gejala', 'Solusi'], [
    ('Rebuild package', 'cd ~/even-robot && source /opt/ros/humble/setup.bash && colcon build --packages-select ultrasonic_mobile_robot'),
    ('Error AMENT_TRACE_SETUP_FILES', 'Jangan memakai set -u sebelum source /opt/ros/humble/setup.bash.'),
    ('RViz2 atau Gazebo crash di WSL', 'Gunakan render software: LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=xcb.')], [5.4, 10.6])
heading('7.4 Rubrik Penilaian', 2)
table(['Aspek', 'Bobot', 'Kriteria'], [
    ('Pemahaman arsitektur', '20%', 'Menjelaskan alur perintah, mixing, dan peran tiap komponen.'),
    ('Wiring dan keselamatan', '25%', 'Ground menyatu, ECHO diturunkan, jumper sesuai mode daya, uji dengan roda terangkat.'),
    ('Firmware dan micro-ROS', '20%', 'Upload berhasil, Agent terhubung, topic terlihat.'),
    ('Pengujian penghindar rintangan', '25%', 'Mencatat jarak menghindar, uji sensor timeout dan watchdog.'),
    ('Analisis', '10%', 'Membedakan hasil terukur dari asumsi, menyebut batasan.')], [4.2, 2.0, 9.8])
doc.add_page_break()

# ---------------------------------------------------------------- BAB VIII
heading('BAB VIII. PENGEMBANGAN LANJUTAN', 1)
para('Bab ini merangkum bahan tambahan yang ada di repositori tetapi bukan bagian jalur utama modul: IMU, varian firmware Wi-Fi, dan simulasi Gazebo. Bahan ini cocok dikerjakan setelah Bab VI berjalan lancar.')
heading('8.1 IMU', 2)
para('IMU berisi gyroscope (kecepatan sudut) dan accelerometer (percepatan). Dari gyro sumbu vertikal bisa dihitung sudut hadap robot (yaw) dengan menjumlahkan kecepatan sudut terhadap waktu:')
formula('ψ(t) ≈ ψ(0) + ∫ ωz dt')
para('Gyro tidak pernah membaca persis nol saat diam; selalu ada bias kecil. Bias 0,5°/detik berarti yaw menyimpang 30° dalam satu menit meski robot tidak bergerak. Itu disebut drift. Cara menekannya: kalibrasi saat diam (firmware varian lanjutan mengambil 400 sampel di awal) dan jangan mengandalkan yaw absolut dalam waktu lama.')
para('IMU tidak bisa dipakai mencari posisi X/Y. Percepatan harus diintegrasikan dua kali, dan offset 0,05 m/s² saja menghasilkan kesalahan sekitar ½ × 0,05 × 10² = 2,5 m setelah 10 detik. Penelitian odometri robot beroda memakai IMU sebagai pelengkap encoder roda (Kim et al., 2023; Sungkono et al., 2023). Kegunaan IMU yang realistis untuk robot ini adalah menjaga arah hadap lurus dan mengukur rotasi. Untuk jarak tempuh dibutuhkan encoder.')
heading('8.2 Varian Firmware Wi-Fi dengan 2 L298N dan IMU', 2)
para('Folder firmware/lanjutan/esp32_robot berisi firmware alternatif untuk robot tanpa kabel. Perbedaannya dengan firmware utama:')
table(['Aspek', 'Firmware utama (Kode 6.1)', 'Varian lanjutan'], [
    ('Transport', 'USB Serial 115200', 'Wi-Fi UDP, IP dan port di secrets.h'),
    ('Driver', '1 L298N, motor diparalel per sisi', '2 L298N, satu kanal per motor'),
    ('Sensor', 'HC-SR04', 'HC-SR04 + IMU MPU6050 (I²C 0x68)'),
    ('Topic jarak', '/ultrasonic_distance (Float32, cm)', '/ultrasonic/range (Range, meter)'),
    ('Pengaman jarak', 'Di laptop (node)', 'Di ESP32: maju diblokir ≤ 0,55 m'),
    ('Skala /cmd_vel', 'Ternormalisasi −1..1', 'm/s dan rad/s (±0,35 dan ±1,2), memakai lebar roda 0,32 m'),
    ('Pin', 'ENA 25, IN1 18, IN2 19, ENB 26, IN3 21, IN4 22', 'Lihat README di foldernya')], [3.2, 6.0, 6.8], size=8.2)
para('Alasan memakai Wi-Fi: robot bebas bergerak tanpa kabel (lihat Mode 2 di 4.6), dan komputer bisa menerima banyak topic sensor. Kelemahannya, jaringan bisa lambat atau putus, sehingga timeout perintah di ESP32 menjadi wajib. BLE bisa jadi alternatif remote sederhana jarak dekat, tetapi tidak bisa langsung menggantikan micro-ROS: protokol GATT untuk perintah dan telemetri harus dirancang sendiri. Wiring varian ini ditunjukkan pada gambar berikut.')
figure(FIG/'wiring-konseptual.png', 'Gambar 6. Wiring konseptual varian lanjutan (2 L298N + IMU). Pin detail ada di README folder varian.', 6.0)
para('Karena varian ini memakai 2 L298N dan IMU, ia tidak cocok dengan wiring di Bab IV. Jangan mengupload varian ini ke robot yang dirakit sesuai Bab IV tanpa menyesuaikan pin.')
heading('8.3 Simulasi Gazebo', 2)
para('Paket src/even_robot_description berisi simulasi Gazebo Sim untuk robot 4 roda di world labirin, plus model URDF untuk RViz2. Simulasi ini berdiri sendiri dan tidak memakai topic dari Bab III: sensor ultrasonic dan IMU berada di Gazebo Transport (/ultrasonic/range, /imu/data) dan posisi robot di /model/even_robot/odometry. Panduan lengkapnya ada di doc/panduan-simulasi.md. Ringkasnya:')
code('''
source /opt/ros/humble/setup.bash
cd ~/even-robot && colcon build --symlink-install
source install/setup.bash
ros2 launch even_robot_description simulation.launch.py
ros2 run even_robot_description teleop_wasd.py      # terminal kedua
''')
para('Teleop WASD pada simulasi memblokir gerak maju bila jarak depan ≤ 0,55 m atau data sensor kedaluwarsa. Simulasi memakai roda ideal, jadi PWM, jatuh tegangan L298N, arus motor, dan baterai belum dimodelkan. Berhasil di simulasi belum berarti nilai PWM di hardware sudah pas.')
callout('Catatan', 'Simulator RViz2 dengan node robot_simulator.py yang disebut di panduan acuan (package yang sama dengan obstacle_avoider) tidak termasuk di repositori ini. Simulasi yang tersedia di sini adalah Gazebo di atas.', 'FFF1DF')
heading('8.4 Langkah Pengembangan', 2)
reset_numbering()
for x in ['Tambahkan pengaman jarak di firmware (bukan hanya di node), supaya robot berhenti walaupun laptop salah perintah.',
          'Ganti pulseIn yang menahan loop sampai 30 ms dengan pembacaan berbasis interrupt atau timer.',
          'Tambahkan encoder pada roda agar bisa menghitung odometri dan menjalankan PID kecepatan.',
          'Pasang IMU, kalibrasi saat diam, lalu gunakan yaw untuk menjaga arah lurus.',
          'Tambahkan sensor di samping dan belakang, atau tombol stop fisik.',
          'Pindahkan ke Wi-Fi setelah mode USB stabil, dan sesuaikan catu daya (Mode 2).',
          'Pasang ros_gz bridge agar data Gazebo muncul sebagai topic ROS dan bisa dilihat di RViz2.']: numbered(x)
callout('Ringkasan', 'L298N mengatur arah dan daya motor, tetapi tanpa encoder kendalinya tetap open-loop. Satu ultrasonic depan bisa mencegah tabrakan ke depan, namun tidak melindungi sisi dan belakang. IMU dan encoder adalah langkah berikutnya bila robot perlu menjaga arah dan mengetahui jarak tempuh.')
doc.add_page_break()

# ---------------------------------------------------------------- Glosarium, latihan
heading('GLOSARIUM', 1)
table(['Istilah', 'Arti'], [
    ('Agent micro-ROS', 'Program di laptop yang meneruskan pesan dari ESP32 ke jaringan ROS 2.'),
    ('Dead zone', 'Rentang PWM kecil yang belum cukup memutar motor.'),
    ('Differential drive', 'Penggerak yang mengatur arah dari selisih kecepatan roda kiri dan kanan.'),
    ('Drift', 'Kesalahan estimasi yang membesar seiring waktu.'),
    ('Duty cycle', 'Persentase waktu sinyal PWM aktif dalam satu siklus.'),
    ('Encoder', 'Sensor putaran roda atau motor.'),
    ('H-bridge', 'Rangkaian yang bisa membalik arah arus motor.'),
    ('IMU', 'Unit pengukuran inersia: accelerometer dan gyroscope.'),
    ('Mixing', 'Menggabungkan perintah maju dan putar menjadi perintah tiap sisi roda.'),
    ('Open-loop', 'Kendali yang tidak mengukur hasilnya.'),
    ('PWM', 'Pengaturan daya rata-rata dengan menyalakan-mematikan sinyal.'),
    ('Pembagi tegangan', 'Dua resistor seri yang menurunkan tegangan sinyal, di sini 5 V menjadi 3,3 V.'),
    ('Topic', 'Kanal bertipe pesan pada ROS tempat publisher dan subscriber bertukar data.'),
    ('Watchdog', 'Pengaman yang menghentikan motor bila perintah tidak datang dalam batas waktu.'),
    ('Yaw', 'Sudut hadap robot pada bidang lantai.')], [3.8, 12.2])
heading('LATIHAN DAN KUNCI JAWABAN', 1)
reset_numbering()
for q in ['Roda kiri dan kanan menerima perintah sama. Bagaimana gerak robot?',
          'Hitung vL dan vR untuk lin = 0,3 dan ang = −0,2. Ke arah mana robot membelok?',
          'Mengapa PWM 50% tidak sama dengan setengah RPM maksimum?',
          'Hitung PWM kanan untuk vR = 0,5 dengan V_MIN = 80, V_MAX = 200, DEAD = 0,05 (map() bilangan bulat).',
          'Mengapa jumper ENA dan ENB harus dilepas?',
          'Mengapa ECHO HC-SR04 harus melewati pembagi tegangan? Berapa tegangannya setelah pembagi dengan 1 kΩ dan 2 kΩ?',
          'Waktu ECHO 2,9 ms. Berapa jarak bendanya?',
          'Apa yang dilakukan node bila jarak = −1?',
          'Mengapa Agent harus dijalankan sebelum ESP32 di-reset?',
          'Mengapa IMU saja tidak cukup untuk mengetahui posisi X/Y?']: numbered(q)
heading('Kunci Jawaban', 2)
reset_numbering()
for a in ['Robot bergerak lurus (jika traksi dan motor seimbang).',
          'vL = 0,3 − (−0,2) = 0,5 dan vR = 0,3 + (−0,2) = 0,1. Sisi kiri lebih cepat, robot membelok ke kanan.',
          'Motor punya dead zone dan responsnya dipengaruhi beban, tegangan, dan gesekan; hubungan PWM terhadap RPM tidak linear.',
          '(500 − 50) × (200 − 80) / (1000 − 50) + 80 = 450 × 120 / 950 + 80 = 56 + 80 = 136.',
          'Jumper menghubungkan pin enable ke 5 V, sehingga PWM dari ESP32 tidak berpengaruh dan motor hanya bisa berputar penuh.',
          'GPIO ESP32 hanya tahan 3,3 V sedangkan ECHO 5 V. Hasil: 5 × 2/(1+2) ≈ 3,3 V.',
          'd = 0,034 × 2900 / 2 ≈ 49,3 cm.',
          'Node menerbitkan Twist nol sehingga robot berhenti, dan menulis peringatan "Sensor timeout".',
          'Setelah reset ESP32 langsung mencoba membuat sesi dengan Agent. Jika Agent belum ada, inisialisasi gagal dan firmware masuk errLoop.',
          'Posisi dari percepatan membutuhkan integrasi dua kali sehingga kesalahan membesar sangat cepat. Diperlukan sensor lain seperti encoder.']: numbered(a)
doc.add_page_break()

# ---------------------------------------------------------------- Pustaka
heading('DAFTAR PUSTAKA', 1)
references = [
    ('Ferreira, M., Moreira, L., & Lopes, A. (2023). Differential drive kinematics and odometry for a mobile robot using TwinCAT. ', 'Electronic Research Archive', ', 31(4), 1789–1803.'),
    ('Kim, M., Jang, K., & Park, J. (2023). Learning-based inertial-wheel odometry for a mobile robot. ', 'Journal of Korea Robotics Society', ', 18(4), 427–435.'),
    ('Macenski, S., Foote, T., Gerkey, B., Lalancette, C., & Woodall, W. (2022). Robot operating system 2: Design, architecture, and uses in the wild. ', 'Science Robotics', ', 7(66), eabm6074.'),
    ('Stadnik, B., & Wymysłowski, A. (2024). Overview analysis of micro-ROS system as an embedded solution for microcontrollers in automatics and robotics applications. ', 'Przegląd Elektrotechniczny', ', 2024(12), 217.'),
    ('Sungkono, S., Al Azhar, G., Kusuma, A. C., & Izza, S. (2023). Differential drive mobile robot motion accuracy improvement with odometry-compass sensor fusion implementation. ', 'ELKHA: Jurnal Teknik Elektro', ', 15(1), 24–31.'),
    ('Wang, Z., Liu, S., Ji, D., & Yi, W. (2024). Improving real-time performance of micro-ROS with priority-driven chain-aware scheduling. ', 'Electronics', ', 13(9), Article 1658.'),
    ('Yanmida, D. Z., Imam, A. S., & Alim, S. A. (2023). Obstacle detection and anti-collision robot using ultrasonic sensor. ', 'Elektrika: Journal of Electrical Engineering', ', 22(1), 11–14.'),
]
for lead, journal, details in references:
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0); p.paragraph_format.space_after = Pt(8)
    p.add_run(lead); run = p.add_run(journal); run.italic = True; p.add_run(details)

doc.core_properties.title = 'Modul Pembelajaran Robot Mobile 4 Roda Berbasis ESP32 dan micro-ROS'
doc.core_properties.subject = 'ESP32, L298N, HC-SR04, micro-ROS, ROS 2'
doc.core_properties.author = 'UKM Robotika Telkom University Surabaya'
doc.core_properties.keywords = 'modul, robot mobile, ESP32, micro-ROS, ROS 2, ultrasonic'
doc.save(OUT)
print(OUT)
