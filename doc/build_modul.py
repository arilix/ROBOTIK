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
    fig, ax = plt.subplots(figsize=(10, 3.35))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.4); ax.axis('off')
    boxes = [
        (0.2, 1.15, 1.65, 1.0, 'Operator', 'Keyboard / remote', '#E9F1F6'),
        (2.25, 1.15, 2.05, 1.0, 'ESP32', 'micro-ROS over Wi-Fi', '#E6F2F2'),
        (4.75, 1.15, 2.0, 1.0, 'L298N × 2', 'direction + PWM', '#FFF1DF'),
        (7.2, 1.15, 2.25, 1.0, '4 motor / robot', 'differential drive', '#F8E9E9'),
    ]
    for x, y, w, h, title, sub, color in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=0.12',
                                    linewidth=1.5,edgecolor=NAVY,facecolor=color))
        ax.text(x+w/2,y+0.66,title,ha='center',va='center',fontsize=12,fontweight='bold',color=NAVY)
        ax.text(x+w/2,y+0.30,sub,ha='center',va='center',fontsize=9,color=INK)
    for x1,x2 in [(1.86,2.22),(4.32,4.72),(6.77,7.17)]:
        ax.add_patch(FancyArrowPatch((x1,1.65),(x2,1.65),arrowstyle='-|>',mutation_scale=14,lw=1.7,color=BLUE))
    ax.text(3.25,2.48,'/cmd_vel',ha='center',fontsize=9,color=BLUE)
    ax.text(5.72,2.48,'GPIO arah + duty cycle',ha='center',fontsize=9,color=BLUE)
    # Sensor feedback into ESP32
    for x, title, sub in [(2.7,'IMU MPU','gyro + percepatan'),(4.9,'Ultrasonic depan','jarak obstacle')]:
        ax.add_patch(FancyBboxPatch((x,0.05),1.75,0.72,boxstyle='round,pad=0.03,rounding_size=0.1',
                                    linewidth=1.2,edgecolor=BLUE,facecolor='#F1F7FA'))
        ax.text(x+0.875,0.52,title,ha='center',fontsize=9,fontweight='bold',color=NAVY)
        ax.text(x+0.875,0.25,sub,ha='center',fontsize=8,color=INK)
    ax.add_patch(FancyArrowPatch((3.55,0.79),(3.42,1.12),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=BLUE))
    ax.add_patch(FancyArrowPatch((5.1,0.79),(4.0,1.12),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=RED))
    ax.text(5,3.08,'Arsitektur perangkat keras yang direncanakan',ha='center',fontsize=13,fontweight='bold',color=NAVY)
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
r=p.add_run('ESP32  •  L298N  •  IMU MPU  •  ULTRASONIC  •  ROS 2'); r.bold=True; r.font.name='Liberation Sans'; r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string(BLUE.replace('#',''))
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
para('Modul ini ditulis untuk anggota UKM Robotika yang baru mulai membuat robot beroda dengan ESP32. Robot yang dibahas punya empat roda, digerakkan empat motor DC lewat dua driver L298N, dan dilengkapi satu IMU serta satu sensor ultrasonic di bagian depan. Perintah gerak dikirim lewat Wi-Fi memakai micro-ROS, dan seluruh perilakunya bisa dicoba dulu di simulasi Gazebo sebelum menyentuh hardware.')
para('Urutan belajarnya sengaja dibuat dari yang paling mudah dicoba: pahami dulu cara robot beroda bergerak, jalankan simulasinya, baru rakit dan uji hardware. Dengan urutan ini kesalahan konsep ketahuan di layar komputer, bukan lewat motor yang terbakar atau ESP32 yang rusak.')
para('Satu hal perlu diingat sejak awal. Firmware yang ikut dalam repositori ini masih prototipe dan belum pernah diupload ke board fisik. Pin, chip IMU, versi library, dan karakteristik motor yang Anda pakai harus dicek ulang. Bagian yang sudah terbukti jalan (simulasi) dan bagian yang masih rancangan (hardware) ditandai jelas di tiap bab.')
para('Surabaya, 2026\nUKM Robotika Telkom University Surabaya')
heading('Capaian Pembelajaran', 2)
para('Setelah mengerjakan modul ini, Anda diharapkan bisa:')
for x in [
    'Menghitung kecepatan roda kiri dan kanan dari perintah maju dan putar, lalu menjelaskan mengapa robot membelok.',
    'Menjelaskan tugas ESP32, L298N, PWM, IMU, ultrasonic, ROS 2, micro-ROS, Gazebo, dan RViz2, serta bagaimana semuanya saling terhubung.',
    'Membaca tabel pin, menyambung ground bersama, dan menjaga semua pin ESP32 tetap di 3,3 V.',
    'Menjalankan simulasi, mengendalikan robot dengan keyboard, dan membaca data IMU, jarak, serta odometri.',
    'Menguji fitur berhenti otomatis di depan obstacle dan mencatat hasilnya dalam bentuk angka.'
]: bullet(x)
callout('Soal nama chip IMU', 'Di dokumen proyek tertulis “MPU 4050”, padahal firmware memakai register MPU6050 (WHO_AM_I 0x68). Lihat tulisan di chip atau modul Anda sebelum upload. Tidak semua chip seri MPU memakai register yang sama, dan salah chip berarti data yang terbaca tidak berarti apa-apa.', 'FFF1DF')
doc.add_page_break()

# ---------------------------------------------------------------- Daftar isi
heading('Daftar Isi', 1)
toc_items = ['Kata Pengantar', 'Capaian Pembelajaran', 'BAB I. PENDAHULUAN', 'BAB II. DASAR TEORI', 'BAB III. PERANCANGAN SISTEM',
             'BAB IV. PERANGKAT KERAS DAN WIRING', 'BAB V. PERANGKAT LUNAK DAN SIMULASI', 'BAB VI. KEGIATAN PRAKTIKUM',
             'BAB VII. PENGUJIAN DAN EVALUASI', 'BAB VIII. PENUTUP DAN PENGEMBANGAN', 'GLOSARIUM', 'LATIHAN DAN KUNCI JAWABAN', 'DAFTAR PUSTAKA']
for label in toc_items:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    p.add_run(label.title() if label.isupper() and not label.startswith('BAB') else label); p.add_run('\t' + str(PAGES.get(label, '')))
para('Nomor halaman mengikuti edisi PDF.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB I
heading('BAB I. PENDAHULUAN', 1)
heading('1.1 Latar Belakang', 2)
para('Robot beroda terlihat sederhana: kasih perintah maju, roda berputar, robot jalan. Kenyataannya dua motor yang dikasih sinyal sama hampir tidak pernah berputar sama cepat. Baterai yang mulai turun, lantai licin, atau beban yang tidak seimbang bikin robot melenceng. Karena itu kita perlu terbiasa membedakan tiga hal: apa yang diperintahkan, apa yang benar-benar terjadi, dan apa yang bisa diukur sensor.')
para('Di robot ini, ESP32 menerima perintah lewat Wi-Fi, lalu mengatur arah dan daya motor melalui L298N. IMU melaporkan seberapa cepat robot berputar, dan ultrasonic melaporkan jarak ke benda di depan. Di sisi komputer, ROS 2 dipakai supaya program-program (teleop, logger, visualisasi) bisa dibuat terpisah tapi tetap saling bertukar data. micro-ROS adalah versi ringan dari komunikasi itu yang bisa jalan di mikrokontroler seperti ESP32 (Macenski et al., 2022; Stadnik & Wymysłowski, 2024).')
heading('1.2 Gambaran Proyek', 2)
para('Robotnya bertipe differential drive. Empat motor dibagi dua kelompok, kiri dan kanan, dan tiap kelompok selalu diberi perintah yang sama. Dua modul L298N dipakai supaya setiap motor punya kanal sendiri, jadi tidak ada dua motor yang berbagi satu kanal. Belum ada encoder, sehingga motor dikendalikan open-loop: ESP32 hanya menentukan arah dan seberapa besar PWM-nya, tanpa tahu berapa RPM yang akhirnya dicapai roda.')
para('Isi repositori yang dipakai di modul ini:')
for x in [
    'world Gazebo berupa labirin dengan dinding statis,',
    'model SDF untuk Gazebo dan URDF untuk RViz2,',
    'skrip teleop WASD yang memblokir gerak maju kalau ada obstacle terlalu dekat,',
    'firmware ESP32 (prototipe) dengan micro-ROS lewat Wi-Fi.',
]: bullet(x)
heading('1.3 Tujuan dan Batasan', 2)
for x in [
    'Memahami jalur perintah dari operator sampai motor, dan jalur data sensor kembali ke pengendali.',
    'Mengamati bagaimana IMU dan ultrasonic bereaksi saat robot diam, berputar, dan mendekati dinding.',
    'Memahami kenapa IMU tidak bisa dipakai untuk mendapat posisi X/Y, dan kenapa PWM tanpa encoder bukan kendali kecepatan.',
    'Menguji logika berhenti otomatis di simulasi sebelum mencobanya di robot sungguhan.'
]: bullet(x)
callout('Batasan simulasi', 'Gazebo menggerakkan roda secara ideal. Hal-hal berikut belum dimodelkan: PWM dari ESP32, tegangan yang hilang di L298N, arus motor, kondisi baterai, dan variasi gesekan. Jadi robot yang mulus di simulasi belum tentu mulus di meja kerja. RViz2 juga baru menampilkan model URDF dan belum mengikuti posisi robot di Gazebo.')
heading('1.4 Prasyarat', 2)
para('Anda sebaiknya sudah paham tegangan dan arus DC, logika digital, pemrograman C/C++ dasar, dan perintah terminal Linux. Untuk simulasi dibutuhkan Ubuntu 22.04 dengan ROS 2 Humble, colcon, Gazebo Sim, dan RViz2. Untuk hardware dibutuhkan catu daya motor yang sesuai dan multimeter. Rincian lengkap ada di dokumen persyaratan sistem pada repositori.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB II
heading('BAB II. DASAR TEORI', 1)
heading('2.1 Robot Differential Drive', 2)
para('Pada differential drive, robot tidak punya setir. Arah gerak ditentukan murni dari selisih kecepatan roda kiri dan kanan. Kalau kedua sisi sama cepat, robot lurus. Kalau sisi kanan lebih cepat dari kiri, robot membelok ke kiri. Kalau satu sisi maju dan sisi lainnya mundur dengan kecepatan sama, robot berputar di tempat. Pada robot empat roda ini, dua roda di satu sisi diperlakukan sebagai satu kesatuan.')
figure(FIG/'kinematika-differential-drive.png', 'Gambar 1. Sumbu robot (x ke depan, y ke kiri) dan kecepatan sisi kiri vL dan kanan vR.', 5.6)
para('Beberapa besaran yang dipakai: v adalah kecepatan maju robot (m/s), ω adalah kecepatan putar robot (rad/s, positif berarti berputar ke kiri), B adalah jarak antara sisi kiri dan kanan roda, dan r adalah jari-jari roda. Kecepatan linear tiap sisi roda (dalam m/s) dihitung dari:')
formula('vL = v − ω·B/2          vR = v + ω·B/2')
para('Artinya ketika robot berputar ke kiri (ω positif), sisi kanan harus lebih cepat dan sisi kiri lebih lambat, masing-masing selisih ω·B/2 dari kecepatan rata-rata. Kalau yang ingin diketahui adalah kecepatan putar roda dalam rad/s, bagi dengan jari-jari: ωroda = vsisi / r.')
callout('Contoh hitungan', 'Robot di proyek ini memakai B = 0,32 m dan r = 0,065 m (sesuai model Gazebo). Perintah v = 0,2 m/s dan ω = 1,0 rad/s memberi vL = 0,2 − 1,0×0,16 = 0,04 m/s dan vR = 0,2 + 0,16 = 0,36 m/s. Roda kanan hampir sembilan kali lebih cepat dari kiri, jadi robot membelok cukup tajam ke kiri sambil maju pelan.', 'EAF1F5')
para('Ini model ideal. Pada robot sungguhan, roda sedikit tergelincir saat membelok (apalagi pada empat roda, karena roda depan dan belakang di satu sisi menyeret ke samping), ban punya karet yang menekuk, dan motor tidak persis sama. Akibatnya nilai B efektif di lantai sering sedikit lebih besar dari jarak yang diukur dengan penggaris (Ferreira et al., 2023). Karena itu ukur dulu putaran 360° robot Anda di lantai sebelum percaya pada angka rumus.')
heading('2.2 Motor DC, L298N, dan PWM', 2)
para('Motor DC berputar ke satu arah jika terminalnya diberi tegangan dengan polaritas tertentu, dan berputar ke arah sebaliknya jika polaritasnya dibalik. Rangkaian yang bisa membalik polaritas itu disebut H-bridge, dan L298N adalah chip H-bridge ganda. Satu chip punya dua kanal, jadi dua modul L298N memberi total empat kanal untuk empat motor.')
para('ESP32 tidak mengalirkan arus motor sama sekali. Ia hanya mengirim sinyal logika 3,3 V ke L298N, dan L298N yang menyalurkan daya dari baterai ke motor. Tiap kanal membutuhkan tiga sinyal: dua pin arah (IN) dan satu pin enable (EN). Tabel di bawah menunjukkan kombinasi untuk satu kanal:')
table(['IN1', 'IN2', 'EN (PWM)', 'Hasil pada motor'], [
    ('HIGH', 'LOW', 'PWM', 'Berputar satu arah, daya mengikuti duty cycle.'),
    ('LOW', 'HIGH', 'PWM', 'Berputar ke arah sebaliknya.'),
    ('LOW', 'LOW', 'apa saja', 'Motor dilepas dan berhenti perlahan (coast).'),
    ('HIGH', 'HIGH', 'apa saja', 'Kedua terminal motor dihubungkan ke level yang sama, motor mengerem.')], [1.6, 1.6, 2.8, 10.0])
para('Untuk mengatur seberapa kencang motor berputar dipakai PWM (pulse-width modulation). Pin EN dinyalakan dan dimatikan sangat cepat; firmware ini memakai 20 kHz sehingga dengungnya tidak terdengar. Duty cycle adalah persentase waktu pin menyala dalam satu siklus. Duty 100% berarti motor dapat daya penuh, duty 25% berarti daya rata-ratanya sekitar seperempat. Dengan resolusi 8 bit, nilai duty 0 sampai 255.')
callout('PWM bukan RPM', 'Duty 50% tidak membuat motor berputar setengah dari kecepatan maksimum. Motor DC baru mulai berputar setelah duty melewati ambang tertentu (dead zone) karena harus melawan gesekan gearbox. Di atas ambang itu, kecepatannya ikut berubah oleh beban, tegangan baterai, dan permukaan. Firmware menangani dead zone dengan PWM_MIN_START = 55, jadi perintah terkecil pun langsung mendapat duty 55 dari 255.', 'FFF1DF')
heading('2.3 Open-loop dan Closed-loop', 2)
para('Kendali open-loop berarti pengendali memberi perintah tanpa memeriksa hasilnya. Closed-loop berarti hasil diukur, dibandingkan dengan target, dan selisihnya dipakai untuk mengoreksi perintah berikutnya. PID adalah salah satu cara menghitung koreksi itu. Agar PID kecepatan bisa jalan, harus ada sensor yang mengukur kecepatan roda, umumnya encoder.')
table(['Jenis kendali', 'Syarat', 'Status di proyek ini'], [
    ('Open-loop PWM', 'Hanya perintah duty cycle.', 'Dipakai. Cukup untuk prototipe awal.'),
    ('PID kecepatan roda', 'Target RPM dan RPM terukur dari encoder.', 'Belum bisa, karena belum ada encoder.'),
    ('Koreksi arah memakai yaw IMU', 'Yaw atau yaw-rate dari IMU.', 'Rencana tahap berikutnya. Menjaga robot lurus, tetapi tidak mengukur RPM maupun jarak tempuh.')], [4.0, 5.6, 6.4])
para('Perhatikan bahwa koreksi arah dari IMU tetap closed-loop, hanya saja yang diukur adalah arah hadap robot, bukan kecepatan roda. Dua hal itu tidak boleh dicampur: robot yang bisa menjaga lurus belum tentu tahu seberapa cepat atau seberapa jauh ia berjalan.')
heading('2.4 IMU: Gyroscope dan Accelerometer', 2)
para('IMU (inertial measurement unit) berisi dua sensor. Gyroscope mengukur kecepatan sudut, yaitu seberapa cepat robot berputar pada tiap sumbu. Accelerometer mengukur percepatan, termasuk percepatan gravitasi, sehingga saat robot diam rata di lantai sumbu z-nya akan membaca sekitar 9,8 m/s².')
para('Dari gyro sumbu z kita bisa mendapat sudut hadap (yaw) dengan menjumlahkan kecepatan sudut terhadap waktu:')
formula('ψ(t) ≈ ψ(0) + ∫ ωz dt')
para('Masalahnya, gyro tidak pernah membaca persis nol saat diam. Selalu ada offset kecil (bias). Kalau bias 0,5°/detik, setelah satu menit yaw sudah menyimpang 30° padahal robot tidak bergerak. Inilah drift. Mitigasinya: kalibrasi saat robot diam (firmware mengambil 400 sampel di awal untuk menghitung bias) dan jangan mengandalkan yaw absolut dalam waktu lama.')
para('Dengan accelerometer, orang kadang tergoda mencari posisi dengan mengintegrasikan percepatan dua kali. Itu tidak bisa dipakai. Offset 0,05 m/s² saja, setelah 10 detik, memberi kesalahan posisi sekitar ½ × 0,05 × 10² = 2,5 meter. Penelitian odometri robot beroda memakai IMU sebagai pelengkap encoder, bukan pengganti (Kim et al., 2023; Sungkono et al., 2023). Karena robot ini belum punya encoder, modul ini tidak mengklaim posisi X/Y dari hardware.')
heading('2.5 Sensor Ultrasonic', 2)
figure(FIG/'ultrasonic-depan.png', 'Gambar 2. Sensor depan hanya melihat sektor sempit di depan robot.', 5.8)
para('Sensor ultrasonic bertipe HC-SR04 punya dua pin kendali. ESP32 memberi pulsa singkat (±10 µs) ke TRIG, sensor memancarkan gelombang suara ultrasonik, lalu pin ECHO tetap HIGH selama sensor menunggu pantulan. Lama ECHO HIGH itulah waktu pulang-pergi gelombang.')
formula('d = c × Δt / 2')
para('c adalah kecepatan suara di udara (sekitar 343 m/s pada 20 °C) dan Δt adalah lama ECHO HIGH. Dibagi dua karena gelombang menempuh jarak itu dua kali, pergi dan pulang. Contoh: Δt = 3,2 ms memberi d = 343 × 0,0032 / 2 ≈ 0,55 m, tepat di ambang berhenti robot.')
para('Hasilnya tidak selalu akurat. Permukaan miring memantulkan suara ke arah lain sehingga sensor mengira benda jauh atau tidak ada. Bahan lunak seperti kain menyerap suara. Dan sensor tunggal hanya melihat sektor sempit di depan, jadi samping dan belakang robot tidak terpantau. Studi robot anti-tabrak berbasis ultrasonic memang menunjukkan pendekatan ini berguna (Yanmida et al., 2023), tetapi tingkat keberhasilannya bergantung pada robot, benda, dan ruangan yang dipakai, jadi tetap harus diuji ulang di robot Anda.')
heading('2.6 ROS 2, micro-ROS, Gazebo, dan RViz2', 2)
para('ROS 2 memecah program robot menjadi node yang berkomunikasi lewat topic. Satu node menerbitkan pesan (publisher), node lain berlangganan (subscriber). Contohnya: node teleop menerbitkan perintah gerak ke topic /cmd_vel, dan node di robot berlangganan topic yang sama. Tipe pesan perintah gerak adalah geometry_msgs/msg/Twist, yang membawa linear.x (maju/mundur) dan angular.z (putar).')
para('ESP32 terlalu kecil untuk menjalankan ROS 2 penuh, sehingga dipakai micro-ROS. ESP32 menjalankan client micro-ROS, lalu program micro-ROS Agent di komputer meneruskan pesannya ke jaringan ROS 2. Karena ESP32 punya memori kecil dan harus menjalankan banyak tugas bergantian, penjadwalan callback dan latensi jaringan ikut menentukan seberapa responsif robot (Wang et al., 2024).')
para('Gazebo Sim adalah simulator fisika: ia menghitung gerak, tabrakan, dan hasil sensor. RViz2 hanya visualisasi data ROS (model, TF, topic), tidak punya fisika. Di workspace ini bridge ros_gz belum terpasang, sehingga data Gazebo belum muncul sebagai topic ROS. Akibatnya Gazebo dipakai untuk melihat robot bergerak, sedangkan RViz2 hanya menampilkan model URDF.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB III
heading('BAB III. PERANCANGAN SISTEM', 1)
heading('3.1 Arsitektur Sistem', 2)
figure(FIG/'arsitektur-sistem.png', 'Gambar 3. Aliran perintah dan sensor pada robot yang direncanakan.', 6.2)
para('Operator mengirim perintah gerak dari komputer. Perintah lewat micro-ROS Agent, menyeberang lewat Wi-Fi ke ESP32, dan di sana diterjemahkan menjadi sinyal arah dan PWM untuk dua L298N. IMU dan ultrasonic dibaca langsung oleh ESP32. Keputusan berhenti karena obstacle dibuat di ESP32 juga, sehingga robot tetap berhenti walaupun Wi-Fi terputus atau komputer lambat (Macenski et al., 2022; Stadnik & Wymysłowski, 2024).')
heading('3.2 Dari Perintah Twist ke PWM Motor', 2)
para('Firmware mengubah v (linear.x) dan ω (angular.z) menjadi nilai motor kiri dan kanan dengan langkah berikut:')
reset_numbering()
for x in [
    'Jika tidak ada perintah baru dalam 500 ms, v dan ω dianggap 0.',
    'Jika v > 0 dan jarak depan ≤ 0,55 m (atau data jarak kedaluwarsa), v dijadikan 0.',
    'v dibatasi ±0,35 m/s dan ω dibatasi ±1,2 rad/s.',
    'Hitung vL = v − ω·B/2 dan vR = v + ω·B/2 dengan B = 0,32 m.',
    'Bagi dengan 0,35 untuk mendapat nilai −1 sampai +1 per sisi. Nilai di luar rentang dipotong.',
    'Nilai tiap sisi diubah menjadi duty: 55 + |nilai| × (255 − 55). Tanda nilai menentukan pin IN1/IN2.']: numbered(x)
callout('Contoh', 'Perintah v = 0,2 dan ω = 1,0. Kiri: (0,2 − 0,16)/0,35 = 0,11, duty = 55 + 0,11×200 ≈ 77. Kanan: (0,2 + 0,16)/0,35 = 1,03, dipotong menjadi 1,0, duty = 255. Sisi kanan mentok di PWM maksimum, jadi selisih kecepatan di robot nyata akan sedikit lebih kecil dari hitungan ideal.', 'EAF1F5')
table(['Perintah', 'Gerak ideal', 'Motor sisi'], [
    ('v > 0, ω = 0', 'Maju lurus', 'Kiri dan kanan maju, duty sama.'),
    ('v < 0, ω = 0', 'Mundur lurus', 'Kiri dan kanan mundur.'),
    ('v = 0, ω > 0', 'Putar kiri di tempat', 'Kiri mundur, kanan maju.'),
    ('v = 0, ω < 0', 'Putar kanan di tempat', 'Kiri maju, kanan mundur.')], [3.0, 4.6, 8.0])
heading('3.3 Logika Berhenti di Depan Obstacle', 2)
para('Aturan di firmware dan di teleop simulasi sama: komponen maju dipaksa nol jika jarak depan ≤ 0,55 m atau data jarak lebih tua dari 500 ms. Berhenti tidak membutuhkan PID. Cukup turunkan PWM ke nol dan matikan kedua pin arah. Mundur dan berputar tetap diizinkan supaya operator bisa mengeluarkan robot dari jalan buntu, dan itu konsekuensi yang perlu dipahami: karena sensor menghadap ke depan, robot bisa saja mundur menabrak sesuatu di belakangnya.')
table(['Kondisi', 'Tindakan'], [
    ('Jarak valid dan > 0,55 m', 'Perintah maju diteruskan.'),
    ('Jarak ≤ 0,55 m', 'Komponen maju dijadikan nol; putar dan mundur masih boleh.'),
    ('Data jarak tidak ada atau kedaluwarsa', 'Maju diblokir sampai ada data baru yang valid.'),
    ('Tidak ada perintah selama 500 ms', 'Semua motor berhenti.')], [5.4, 10.2])
callout('0,55 m hanyalah angka awal', 'Jarak aman bergantung pada kecepatan, bobot robot, dan waktu respons. Robot yang melaju 0,35 m/s dan butuh 0,3 detik untuk bereaksi sudah bergerak sekitar 0,1 m sebelum motor berhenti, ditambah jarak meluncur setelah motor mati. Ukur jarak henti sebenarnya di hardware, lalu tambahkan margin.')
heading('3.4 Peran IMU', 2)
para('Di versi ini IMU hanya diterbitkan sebagai data (/imu/data): percepatan, kecepatan sudut, dan orientasi. Firmware memperkirakan roll dan pitch dengan complementary filter sederhana dan yaw dari integrasi gyro. Data itu belum dipakai untuk mengoreksi motor. Pemakaian untuk menjaga robot lurus adalah pengembangan berikutnya.')
heading('3.5 Topic dan Pesan', 2)
table(['Dari → ke', 'Topic / tipe', 'Isi dan catatan'], [
    ('Teleop → ESP32', '/cmd_vel · Twist', 'linear.x dan angular.z. Dianggap kedaluwarsa setelah 500 ms.'),
    ('ESP32 → komputer', '/imu/data · Imu', 'Percepatan, kecepatan sudut, orientasi. Yaw bisa drift.'),
    ('ESP32 → komputer', '/ultrasonic/range · Range', 'Satu jarak dari sensor depan.'),
    ('Teleop → Gazebo', '/safe_cmd_vel · gz.msgs.Twist', 'Perintah setelah disaring interlock, dibaca plugin DiffDrive.'),
    ('Gazebo', '/model/even_robot/odometry', 'Posisi dari model roda simulasi. Belum menjadi topic ROS.')], [3.4, 5.0, 7.6])
heading('3.6 Keselamatan dan Komunikasi', 2)
para('Wi-Fi bisa lambat, putus, atau macet, dan ESP32 tidak boleh terus menjalankan perintah terakhir ketika itu terjadi. Itulah gunanya timeout 500 ms. Pengecekan jarak juga dilakukan di ESP32, bukan di komputer. Meski begitu, satu sensor depan tidak membuat robot aman di semua arah. Selama pengujian awal, angkat roda, siapkan saklar pemutus daya yang mudah dijangkau, dan jangan biarkan robot berjalan tanpa diawasi.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB IV
heading('BAB IV. PERANGKAT KERAS DAN WIRING', 1)
heading('4.1 Daftar Komponen', 2)
table(['Komponen', 'Jumlah', 'Fungsi dan catatan'], [
    ('Board ESP32', '1', 'Pengendali utama: Wi-Fi, GPIO, PWM (LEDC), I²C.'),
    ('Modul L298N', '2', 'Satu kanal per motor. Cek arus stall motor terhadap batas driver.'),
    ('Motor DC + gearbox + roda', '4', 'Dua di kiri, dua di kanan. Belum memakai encoder.'),
    ('IMU MPU', '1', 'Firmware memakai register MPU6050 di alamat I²C 0x68.'),
    ('Ultrasonic (kelas HC-SR04)', '1', 'Menghadap ke depan, pin TRIG dan ECHO.'),
    ('Baterai / catu motor', '1', 'Tegangan dan arus mengikuti spesifikasi motor.'),
    ('Pembagi tegangan 1 kΩ + 2 kΩ', '1 set', 'Menurunkan ECHO 5 V ke sekitar 3,3 V.')], [4.8, 1.8, 9.4])
heading('4.2 Skema Konseptual', 2)
figure(FIG/'wiring-konseptual.png', 'Gambar 4. Diagram blok wiring. Pin detail ada di tabel 4.3.', 6.3)
heading('4.3 Tabel Pin', 2)
table(['Bagian', 'Enable (PWM)', 'Pin arah', 'Keterangan'], [
    ('Motor kiri depan', 'ENA → GPIO 25', 'IN1 → 26, IN2 → 27', 'L298N kiri, OUT1/OUT2'),
    ('Motor kiri belakang', 'ENB → GPIO 14', 'IN3 → 16, IN4 → 17', 'L298N kiri, OUT3/OUT4'),
    ('Motor kanan depan', 'ENA → GPIO 32', 'IN1 → 33, IN2 → 18', 'L298N kanan, OUT1/OUT2'),
    ('Motor kanan belakang', 'ENB → GPIO 19', 'IN3 → 23, IN4 → 13', 'L298N kanan, OUT3/OUT4'),
    ('IMU', '—', '—', 'SDA → GPIO 21, SCL → GPIO 22'),
    ('Ultrasonic', '—', '—', 'TRIG → GPIO 4, ECHO → GPIO 35 (lewat pembagi)')], [3.7, 3.2, 4.0, 5.1])
para('Pin ini adalah contoh dari firmware. Cek pinout board ESP32 yang Anda pakai: beberapa GPIO berfungsi khusus saat boot (strapping), dan GPIO 34–39 hanya bisa jadi input. Pada L298N, lepas jumper ENA dan ENB supaya pin enable bisa diberi PWM. Kalau jumper dibiarkan terpasang, enable selalu HIGH dan PWM dari ESP32 tidak berpengaruh.')
heading('4.4 Catu Daya dan Ground', 2)
for x in [
    'Motor mengambil daya dari baterai lewat terminal suplai L298N. Jangan ambil dari pin 3V3 ESP32.',
    'Satukan ground: negatif baterai, kedua L298N, ESP32, IMU, dan ultrasonic. Tanpa ground bersama, sinyal logika tidak punya acuan dan motor bisa bergerak acak.',
    'GPIO ESP32 bekerja di 3,3 V dan tidak tahan 5 V. ECHO dari HC-SR04 mengeluarkan 5 V, jadi harus melewati pembagi tegangan atau level shifter.',
    'Cek tegangan kerja modul IMU dan apakah pull-up I²C-nya tersambung ke 5 V. Jalur SDA/SCL tidak boleh tertarik ke 5 V.',
    'Daya ESP32 sebaiknya dari USB atau buck converter. Jangan sambungkan dua sumber 5 V yang bisa saling mengalir balik lewat regulator L298N.',
    'Hitung arus stall tiap motor (arus saat roda tertahan) dan pastikan L298N serta baterai sanggup. L298N cukup boros tegangan, sehingga motor 6 V pada baterai 7,4 V akan menerima lebih rendah dari perkiraan.'
]: bullet(x)
heading('Pembagi tegangan untuk ECHO', 3)
code('''
ECHO ──[1 kΩ]──┬── GPIO 35
               └──[2 kΩ]── GND
''')
para('Dua resistor itu membagi 5 V menjadi 5 × 2/(1+2) ≈ 3,3 V. Jika tidak ada resistor 2 kΩ, dua resistor 1 kΩ yang diseri bisa dipakai sebagai pengganti, dan hasilnya sekitar 3,3 V juga karena 5 × 2/3.')
callout('Sebelum daya motor dinyalakan', 'Angkat roda dari lantai. Pastikan polaritas baterai benar, tidak ada GPIO yang menerima 5 V, jumper ENA/ENB sudah dilepas, dan ground sudah menyatu (cek kontinuitas dengan multimeter). Mulai dari PWM rendah.', 'FFF1DF')
doc.add_page_break()

# ---------------------------------------------------------------- BAB V
heading('BAB V. PERANGKAT LUNAK DAN SIMULASI', 1)
heading('5.1 Build Workspace', 2)
para('Perintah di bawah dijalankan sekali setiap perubahan kode, di komputer dengan ROS 2 Humble dan Gazebo Sim:')
code('''
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --symlink-install
source install/setup.bash
''')
para('Setiap terminal baru harus menjalankan dua perintah source (ROS dan workspace) sebelum bisa memakai ros2 launch atau ros2 run.')
heading('5.2 Menjalankan Gazebo dan Teleop', 2)
para('Terminal pertama menjalankan simulator:')
code('ros2 launch even_robot_description simulation.launch.py')
para('Terminal kedua menjalankan kendali keyboard. Fokus harus berada di terminal ini saat menekan tombol:')
code('ros2 run even_robot_description teleop_wasd.py')
table(['Tombol', 'Aksi'], [('W', 'Maju (0,25 m/s). Diblokir jika ultrasonic dekat.'), ('S', 'Mundur.'), ('A / D', 'Putar kiri / kanan (0,8 rad/s).'), ('Space / X', 'Berhenti.'), ('Q', 'Keluar dan mengirim perintah berhenti.')], [3.5, 12.5])
para('Perintah bertahan sampai tombol lain ditekan; jadi tekan X untuk berhenti, jangan hanya melepas tombol. Skrip teleop membaca sensor dari Gazebo Transport, menyaring perintah, lalu menerbitkan hasilnya ke /safe_cmd_vel yang dibaca plugin DiffDrive. Jadi berhenti otomatis hanya berlaku bila robot dikendalikan lewat teleop ini.')
heading('5.3 Topic Sensor dan Odometri', 2)
table(['Topic Gazebo', 'Isi', 'Perintah'], [
    ('/imu/data', 'Orientasi, kecepatan sudut, percepatan', 'gz topic -e -t /imu/data'),
    ('/ultrasonic/range', 'Satu ray jarak (0,02–4 m, 10 Hz)', 'gz topic -e -t /ultrasonic/range'),
    ('/model/even_robot/odometry', 'Posisi dan kecepatan dari model roda', 'gz topic -e -t /model/even_robot/odometry')], [4.6, 5.6, 5.8])
para('Posisi robot ada di pose.position.x dan pose.position.y pada odometri. Angka ini hasil perhitungan plugin dari putaran roda simulasi, bukan dari IMU. Karena ros_gz belum tersedia, topic-topic ini tidak muncul di ros2 topic list.')
heading('5.4 RViz2', 2)
code('ros2 launch even_robot_description rviz.launch.py')
para('RViz2 menampilkan model URDF, TF, dan slider joint. Karena data Gazebo belum dijembatani ke ROS, model di RViz2 tidak ikut bergerak ketika robot di Gazebo berjalan. Gunakan jendela Gazebo untuk melihat gerak sebenarnya.')
heading('5.5 Firmware ESP32 dan micro-ROS', 2)
para('Firmware ada di firmware/esp32/esp32_robot.ino. Fungsinya: menerima /cmd_vel, menggerakkan empat motor, membaca IMU dan ultrasonic, lalu menerbitkan /imu/data dan /ultrasonic/range. Sebelum upload:')
reset_numbering()
for x in ['Salin secrets.h.example menjadi secrets.h, isi SSID, password Wi-Fi, IP komputer, dan port agent. File ini jangan di-commit.',
          'Pasang Arduino-ESP32 core 3.x dan library micro_ros_arduino yang sesuai board.',
          'Cocokkan pin di bagian atas sketch dengan pinout board Anda.',
          'Pastikan chip IMU benar-benar kompatibel MPU6050 (WHO_AM_I 0x68).']: numbered(x)
para('Di komputer, jalankan agent lalu kirim perintah uji:')
code('''
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}}" -r 10
''')
para('Opsi -r 10 berarti perintah dikirim 10 kali per detik. Itu perlu, karena firmware menganggap perintah kedaluwarsa setelah 500 ms. Jika publisher dihentikan, motor berhenti dengan sendirinya. Kompilasi firmware belum pernah diuji pada board fisik; kemungkinan perlu penyesuaian saat pertama kali dicoba.')
doc.add_page_break()

# ---------------------------------------------------------------- BAB VI
heading('BAB VI. KEGIATAN PRAKTIKUM', 1)
heading('Praktikum 1 — Menjalankan Robot di Labirin', 2)
para('Tujuan: mengenali arah sumbu robot dan respons tiap tombol teleop.')
para('Alat: workspace Even Robot, ROS 2 Humble, Gazebo Sim.')
reset_numbering()
for x in ['Build workspace dan source install/setup.bash.',
          'Jalankan simulation.launch.py. Pastikan robot dan dinding labirin tampil.',
          'Jalankan teleop_wasd.py di terminal lain.',
          'Tekan W sekitar dua detik, lalu X. Catat arah gerak robot dan arah mana yang disebut “depan”.',
          'Tekan A, lalu X, lalu D, lalu X. Catat arah putar dan bandingkan dengan perhitungan ω positif = ke kiri.',
          'Tekan S. Catat bahwa tidak ada pengaman saat mundur.']: numbered(x)
table(['Tombol', 'Gerak yang terlihat', 'Sesuai perkiraan? Catatan'], [('W', '', ''), ('S', '', ''), ('A', '', ''), ('D', '', '')], [2.6, 6.4, 7.0])

heading('Praktikum 2 — Ultrasonic dan Berhenti Otomatis', 2)
para('Tujuan: melihat nilai jarak berubah dan mencari titik ketika robot menolak maju.')
reset_numbering()
for x in ['Di terminal ketiga jalankan gz topic -e -t /ultrasonic/range.',
          'Arahkan robot ke dinding dengan W. Perhatikan nilai range mengecil.',
          'Catat range saat robot berhenti. Seharusnya mendekati 0,55 m.',
          'Dengan robot masih menghadap dinding, tekan W lagi. Robot tidak boleh maju.',
          'Tekan A atau D untuk berputar menjauh, lalu W lagi. Maju kembali diizinkan.',
          'Tutup terminal sensor, jalankan ulang teleop, dan perhatikan apa yang terjadi di detik pertama sebelum data sensor tiba.']: numbered(x)
table(['Kondisi', 'Range (m)', 'Maju diizinkan?', 'Posisi odometri (x, y)'], [('Awal', '', '', ''), ('Mendekati ambang', '', '', ''), ('Berhenti otomatis', '', '', ''), ('Setelah menjauh', '', '', '')], [4.2, 3.0, 4.0, 4.8])

heading('Praktikum 3 — Membaca IMU', 2)
para('Tujuan: mengenali bagaimana gyro dan accelerometer bereaksi, dan melihat drift.')
reset_numbering()
for x in ['Jalankan gz topic -e -t /imu/data.',
          'Saat robot diam, catat angular_velocity.z dan linear_acceleration.z selama beberapa detik.',
          'Putar robot dengan A, lalu hentikan dengan X. Amati angular_velocity.z saat berputar dan saat berhenti.',
          'Putar kembali sampai kira-kira menghadap arah awal. Bandingkan orientasi awal dan akhir.',
          'Jawab: apakah data ini memberi tahu posisi x dan y robot? Mengapa tidak?']: numbered(x)
table(['Keadaan', 'angular_velocity.z', 'Orientasi', 'Catatan'], [('Diam', '', '', ''), ('Putar kiri', '', '', ''), ('Putar kanan', '', '', '')], [3.0, 4.0, 4.0, 5.0])

heading('Praktikum 4 — Wiring dan Uji Hardware', 2)
callout('Mulai tanpa catu motor', 'Rakit dan cek semua sambungan dengan baterai motor terlepas. Nyalakan ESP32 lewat USB saja pada tahap awal.', 'FFF1DF')
reset_numbering()
for x in ['Cocokkan tulisan chip IMU dan alamat I²C dengan asumsi firmware. Jika berbeda, jangan upload dulu.',
          'Upload firmware dengan roda terangkat. Cek pembacaan IMU dan ultrasonic lewat serial atau topic.',
          'Sambungkan satu motor ke L298N, beri daya motor, dan uji pada PWM rendah. Catat arah putar.',
          'Ulangi untuk tiap motor. Jika ada yang terbalik, ubah nilai invert motor itu di sketch.',
          'Kirim /cmd_vel maju dan putar. Cek sisi kiri dan kanan bergerak sesuai tabel 3.2.',
          'Letakkan tangan atau papan di depan sensor dan pastikan motor berhenti. Hentikan publisher dan pastikan motor berhenti dalam sekitar setengah detik.']: numbered(x)
heading('Lembar Pencatatan Hardware', 3)
table(['Parameter', 'Nilai / hasil'], [
    ('Tipe board ESP32 dan versi core', ''), ('Identitas IMU dan alamat I²C', ''), ('Tegangan baterai motor saat uji', ''),
    ('PWM terkecil yang membuat tiap motor mulai berputar', ''), ('Arah putar tiap motor sudah benar?', ''),
    ('Range saat maju mulai diblokir', ''), ('Motor berhenti setelah publisher mati (ms)', '')], [8.0, 8.0])
doc.add_page_break()

# ---------------------------------------------------------------- BAB VII
heading('BAB VII. PENGUJIAN DAN EVALUASI', 1)
heading('7.1 Matriks Uji', 2)
table(['ID', 'Skenario', 'Hasil yang diharapkan', 'Status / catatan'], [
    ('T1', 'Tidak ada /cmd_vel lebih dari 500 ms', 'Semua motor berhenti.', ''),
    ('T2', 'Range > 0,55 m, tekan W', 'Robot maju.', ''),
    ('T3', 'Range ≤ 0,55 m, tekan W', 'Robot tidak maju.', ''),
    ('T4', 'Data range kedaluwarsa, tekan W', 'Robot tidak maju.', ''),
    ('T5', 'Mundur ketika ada benda di belakang', 'Tidak ada pengaman. Catat sebagai batasan.', ''),
    ('T6', 'IMU diam, lalu robot diputar', 'Gyro z mengikuti arah putar.', ''),
    ('T7', 'Wi-Fi atau agent diputus', 'Motor berhenti dalam sekitar 500 ms.', '')], [1.1, 5.4, 6.0, 3.5])
heading('7.2 Besaran yang Dicatat', 2)
for x in ['Jarak sensor saat perintah maju mulai ditolak.',
          'Selang waktu dari jarak melewati ambang sampai motor berhenti.',
          'Jarak fisik yang masih ditempuh robot setelah berhenti (ukur dengan penggaris).',
          'Tingkat keberhasilan deteksi pada beberapa jarak, sudut, dan jenis benda.',
          'Bias gyro saat diam dan perubahan yaw setelah satu putaran penuh.']: bullet(x)
para('Di robot fisik, ulangi setiap pengujian minimal lima kali dan catat kecepatan, tegangan baterai, dan jenis lantai. Satu kali berhasil belum membuktikan apa-apa. Hasil di simulasi juga tidak boleh dipakai sebagai bukti bahwa robot nyata tidak akan menabrak. Keberhasilan deteksi ultrasonic sangat dipengaruhi material dan bentuk benda, sehingga angka dari penelitian lain tidak otomatis berlaku untuk robot Anda (Yanmida et al., 2023).')
heading('7.3 Rubrik Penilaian', 2)
table(['Aspek', 'Bobot', 'Kriteria'], [
    ('Pemahaman arsitektur', '20%', 'Bisa menjelaskan alur perintah, motor, IMU, dan ultrasonic.'),
    ('Wiring dan keselamatan', '25%', 'Ground menyatu, ECHO diturunkan, daya motor benar, uji dengan roda terangkat.'),
    ('Pengoperasian simulasi', '20%', 'Build, launch, dan teleop berjalan; data sensor dibaca.'),
    ('Pengujian berhenti otomatis', '25%', 'Mencatat jarak berhenti, menguji data kedaluwarsa dan timeout.'),
    ('Analisis', '10%', 'Membedakan data simulasi, data hardware, dan estimasi.')], [4.2, 2.0, 9.8])
doc.add_page_break()

# ---------------------------------------------------------------- BAB VIII
heading('BAB VIII. PENUTUP DAN PENGEMBANGAN', 1)
para('Modul ini membawa Anda dari konsep gerak differential drive, ke simulasi, sampai firmware dan wiring. Simulasi cocok untuk memahami arah sumbu, data sensor, dan logika berhenti. Hardware menambah banyak hal yang tidak ada di simulasi: arus motor, tegangan yang jatuh di L298N, dead zone, noise sensor, kualitas Wi-Fi, dan posisi pemasangan sensor.')
heading('Langkah Pengembangan', 2)
reset_numbering()
for x in ['Pastikan tipe chip IMU dan sesuaikan alamat serta register di firmware.',
          'Pilih board ESP32 dan lakukan kompilasi dengan versi core dan micro_ros_arduino tertentu.',
          'Uji motor satu per satu: ukur PWM minimum, arus, dan suhu L298N.',
          'Tambahkan encoder agar bisa menghitung odometri roda dan menjalankan PID kecepatan.',
          'Kalibrasi IMU saat diam. Jika perlu heading absolut, pertimbangkan magnetometer, dan perhatikan gangguan magnet dari motor.',
          'Tambahkan tombol stop fisik dan sensor tambahan untuk belakang dan samping.',
          'Pasang ros_gz bridge supaya data Gazebo muncul sebagai topic ROS dan bisa dilihat di RViz2.']: numbered(x)
callout('Ringkasan', 'L298N mengatur arah dan daya motor, tetapi tanpa encoder kendalinya tetap open-loop. IMU baik untuk rotasi, bukan untuk posisi. Satu ultrasonic depan bisa mencegah tabrakan ke depan, namun tidak melindungi sisi dan belakang.')
doc.add_page_break()

# ---------------------------------------------------------------- Glosarium, latihan
heading('GLOSARIUM', 1)
table(['Istilah', 'Arti'], [
    ('Accelerometer', 'Sensor percepatan. Membaca juga gravitasi.'),
    ('Agent micro-ROS', 'Program di komputer yang meneruskan pesan dari ESP32 ke jaringan ROS 2.'),
    ('Dead zone', 'Rentang PWM kecil yang belum cukup untuk memutar motor.'),
    ('Differential drive', 'Penggerak yang mengatur arah dari selisih kecepatan roda kiri dan kanan.'),
    ('Drift', 'Kesalahan estimasi yang membesar seiring waktu.'),
    ('Duty cycle', 'Persentase waktu sinyal PWM berada pada kondisi aktif dalam satu siklus.'),
    ('Encoder', 'Sensor putaran roda atau motor.'),
    ('Gyroscope', 'Sensor kecepatan sudut.'),
    ('H-bridge', 'Rangkaian yang bisa membalik arah arus motor.'),
    ('IMU', 'Unit pengukuran inersia; gabungan accelerometer dan gyroscope.'),
    ('Interlock', 'Aturan yang menahan aksi ketika syarat tertentu terjadi, misalnya larangan maju saat ada obstacle.'),
    ('Odometri', 'Perkiraan gerak relatif robot, biasanya dari encoder roda.'),
    ('Open-loop', 'Kendali yang tidak mengukur hasilnya.'),
    ('PWM', 'Pulse-width modulation; mengatur daya rata-rata dengan menyalakan-mematikan sinyal.'),
    ('Topic', 'Kanal bertipe pesan pada ROS tempat publisher dan subscriber bertukar data.'),
    ('Yaw', 'Sudut hadap robot pada bidang lantai.')], [3.8, 12.2])
heading('LATIHAN DAN KUNCI JAWABAN', 1)
reset_numbering()
for q in ['Roda kiri dan kanan berputar dengan kecepatan sama. Bagaimana gerak robot?',
          'Hitung vL dan vR untuk v = 0,1 m/s dan ω = −0,5 rad/s dengan B = 0,32 m. Ke arah mana robot membelok?',
          'Mengapa PWM 50% tidak sama dengan setengah RPM maksimum?',
          'Data apa yang dibutuhkan untuk PID kecepatan motor?',
          'Mengapa yaw dari gyro mengalami drift?',
          'Apakah IMU saja cukup untuk mengetahui posisi X/Y? Jelaskan.',
          'Waktu ECHO sebuah sensor 2,9 ms. Berapa jarak bendanya jika c = 343 m/s?',
          'Apa yang dilakukan firmware pada perintah maju bila data jarak kedaluwarsa?',
          'Mengapa ECHO 5 V tidak boleh langsung ke GPIO ESP32?',
          'Apa beda Gazebo Sim dan RViz2?']: numbered(q)
heading('Kunci Jawaban', 2)
reset_numbering()
for a in ['Robot bergerak lurus (jika traksi dan motor seimbang).',
          'vL = 0,1 − (−0,5)(0,16) = 0,18 m/s dan vR = 0,1 − 0,08 = 0,02 m/s. Sisi kiri lebih cepat, robot membelok ke kanan.',
          'Motor punya dead zone dan responsnya dipengaruhi beban, tegangan, dan gesekan; hubungan PWM terhadap RPM tidak linear.',
          'Target RPM dan RPM terukur, misalnya dari encoder.',
          'Gyro punya bias kecil. Saat diintegrasikan terhadap waktu, bias itu menumpuk menjadi kesalahan sudut.',
          'Tidak. Integrasi percepatan dua kali membuat kesalahan membesar sangat cepat. Diperlukan sensor lain seperti encoder.',
          'd = 343 × 0,0029 / 2 ≈ 0,50 m.',
          'Gerak maju diblokir (v dijadikan 0) sampai ada data baru yang valid.',
          'GPIO ESP32 bekerja di 3,3 V dan dapat rusak oleh sinyal 5 V.',
          'Gazebo menghitung fisika dan sensor; RViz2 menampilkan data ROS tanpa fisika.']: numbered(a)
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

doc.core_properties.title = 'Modul Pembelajaran Robot Mobile 4 Roda Berbasis ESP32'
doc.core_properties.subject = 'ESP32, L298N, IMU MPU, ultrasonic, micro-ROS, ROS 2, Gazebo'
doc.core_properties.author = 'UKM Robotika Telkom University Surabaya'
doc.core_properties.keywords = 'modul, robot mobile, ESP32, micro-ROS, Gazebo, IMU, ultrasonic'
doc.save(OUT)
print(OUT)
