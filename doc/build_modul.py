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
r=p.add_run('ROBOT MOBILE 4 RODA'); r.bold=True; r.font.name='Liberation Serif'; r.font.size=Pt(20); r.font.color.rgb=RGBColor.from_string('111111')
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

# Front matter
heading('Kata Pengantar',1)
para('Modul ini menjadi panduan belajar dan praktik untuk memahami robot mobile empat roda yang dikendalikan ESP32. Pembahasan mengikuti rancangan proyek: motor DC melalui dua driver L298N, satu IMU MPU, satu sensor ultrasonic di depan, komunikasi micro-ROS melalui Wi-Fi, serta simulasi ROS 2 dan Gazebo.')
para('Materi dimulai dari kinematika gerak, fungsi sensor dan driver, lalu berlanjut ke wiring, simulasi, firmware, dan prosedur pengujian. Setiap bagian membedakan hal yang sudah berjalan di simulasi dari bagian yang masih berupa rancangan hardware. Firmware ESP32 yang disertakan adalah prototipe; kecocokan pin, chip IMU, versi toolchain, dan karakteristik motor harus diverifikasi sebelum digunakan pada robot nyata.')
para('Modul ini tidak menganggap IMU sebagai sensor posisi absolut. IMU berguna untuk membaca percepatan dan rotasi, sedangkan posisi X/Y yang muncul di Gazebo berasal dari odometri model roda. Tanpa encoder atau sumber posisi lain, posisi robot fisik akan sulit diketahui secara akurat.')
para('Surabaya, 2026\nUKM Robotika Telkom University Surabaya')
heading('Capaian Pembelajaran',2)
for x in [
    'Menjelaskan gerak differential drive dan hubungan kecepatan roda dengan gerak robot.',
    'Menjelaskan fungsi ESP32, L298N, PWM, IMU, ultrasonic, ROS 2, micro-ROS, Gazebo, dan RViz2.',
    'Membaca diagram wiring dan mengidentifikasi kebutuhan ground bersama serta level tegangan aman.',
    'Menjalankan simulasi dan teleop, lalu mengamati data IMU, range, serta odometri.',
    'Menyusun uji interlock obstacle dan timeout perintah berdasarkan hasil pengamatan yang terukur.'
]: bullet(x)
callout('Catatan istilah', 'Nama chip yang dimaksud proyek ditulis “MPU 4050”. Firmware contoh memakai register dan identitas MPU6050 (WHO_AM_I 0x68). Cocokkan label chip sebelum upload; jangan menganggap semua modul MPU kompatibel.', 'FFF1DF')
doc.add_page_break()

# Table of contents placeholder; page numbers are filled after first PDF render.
heading('Daftar Isi',1)
toc_items=[
('Kata Pengantar','2'),('Capaian Pembelajaran','2'),
('BAB I. Pendahuluan','4'),('BAB II. Dasar Teori','5'),('BAB III. Perancangan Sistem','8'),
('BAB IV. Perangkat Keras dan Wiring','10'),('BAB V. Perangkat Lunak dan Simulasi','12'),
('BAB VI. Kegiatan Praktikum','13'),('BAB VII. Pengujian dan Evaluasi','15'),
('BAB VIII. Penutup dan Pengembangan','16'),('Glosarium','17'),('Latihan dan Kunci Jawaban','17'),('Daftar Pustaka','18')]
for label, pg in toc_items:
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.6),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    p.add_run(label); p.add_run('\t'+pg)
para('Nomor halaman mengikuti edisi PDF ini. Bab dan tabel dapat diperbarui mengikuti hasil pengujian robot.',style=None)
doc.add_page_break()

# Chapter I
heading('BAB I. PENDAHULUAN',1)
heading('1.1 Latar Belakang',2)
para('Robot mobile bergerak di lingkungan menggunakan roda atau mekanisme lain. Platform empat roda relatif mudah dibuat, tetapi geraknya dipengaruhi perbedaan motor, tegangan baterai, beban, gesekan, dan permukaan lantai. Karena itu, rancangan kendali perlu membedakan perintah yang dikirim, gerak yang benar-benar terjadi, dan data yang tersedia dari sensor.')
para('Pada proyek ini, ESP32 menerima perintah melalui jaringan Wi-Fi dan mengatur arah serta PWM motor memakai L298N. IMU memberi data rotasi dan percepatan, sedangkan ultrasonic mengukur jarak di depan robot. ROS 2 menyediakan komunikasi modular di komputer, dan micro-ROS menghubungkan node mikrokontroler ke ekosistem tersebut (Macenski et al., 2022; Stadnik & Wymysłowski, 2024).')
heading('1.2 Deskripsi Proyek',2)
para('Objek belajar adalah robot differential drive dengan dua kelompok roda: sisi kiri dan sisi kanan. Pada chassis terdapat empat motor, dua kanal L298N per sisi, satu IMU MPU, dan satu ultrasonic yang menghadap ke depan. Kendali awal bersifat open-loop PWM; tidak ada encoder roda dan tidak ada PID kecepatan motor.')
para('Workspace menyediakan world labirin, model SDF untuk Gazebo, deskripsi URDF untuk RViz2, teleop WASD, dan firmware ESP32 prototipe. Simulasi Gazebo memiliki interlock pada jalur teleop: gerak maju dihentikan ketika range dekat atau datanya stale. Di perangkat keras, perlindungan ini juga harus dijalankan lokal di ESP32.')
heading('1.3 Tujuan dan Batasan',2)
for x in [
    'Mengenal alur kendali robot dari operator sampai motor dan sensor.',
    'Mengamati respons IMU dan ultrasonic saat robot diam, berputar, dan mendekati dinding.',
    'Memahami mengapa IMU tidak memberi posisi X/Y absolut dan mengapa PWM tanpa encoder bukan kendali kecepatan tertutup.',
    'Menguji perilaku simulasi sebelum melakukan eksperimen pada chassis fisik.'
]: bullet(x)
callout('Batas lingkup', 'Simulasi menggunakan aktuasi differential-drive ideal. Ia belum memodelkan karakteristik listrik L298N, arus motor, drop tegangan, baterai, maupun variasi gesekan. RViz2 saat ini menampilkan model URDF dan belum mengikuti pose Gazebo secara live.')
heading('1.4 Prasyarat',2)
para('Pembaca sebaiknya mengenal dasar tegangan dan arus DC, logika digital, pemrograman C/C++, serta terminal Linux. Untuk praktik simulasi diperlukan ROS 2 Humble, colcon, Gazebo Sim, dan RViz2. Untuk praktik hardware dibutuhkan catu daya yang sesuai dan alat ukur dasar.')
doc.add_page_break()

# Chapter II
heading('BAB II. DASAR TEORI',1)
heading('2.1 Robot Differential Drive',2)
para('Model differential drive menggerakkan robot dengan mengatur kecepatan roda kiri dan kanan. Pada model dua sisi, roda-roda pada satu sisi dianggap bergerak bersama. Empat motor proyek ini dipasangkan menjadi kelompok kiri dan kanan. Perbedaan kecepatan kedua sisi menghasilkan rotasi robot.')
figure(FIG/'kinematika-differential-drive.png','Gambar 1. Sumbu badan robot, arah maju, dan kecepatan sisi roda.',5.6)
para('Dengan jari-jari efektif roda r, jarak antar sisi roda B, dan kecepatan sudut sisi kiri/kanan ωL dan ωR, kecepatan linear robot v dan kecepatan yaw ω dapat ditulis:')
formula('v = r(ωR + ωL)/2          ω = r(ωR − ωL)/B')
para('Sebaliknya, untuk perintah v dan ω, kecepatan roda ideal adalah:')
formula('ωL = (v − ωB/2)/r          ωR = (v + ωB/2)/r')
para('Robot maju lurus saat ωL ≈ ωR. Robot membelok saat keduanya berbeda. Nilai B dan r perlu diukur pada chassis nyata; deformasi ban, slip, serta perbedaan motor dapat menyebabkan gerak aktual tidak sama dengan model (Ferreira et al., 2023).')
heading('2.2 Motor DC, L298N, PWM, dan PID',2)
para('Motor DC mengubah energi listrik menjadi gerak putar. L298N adalah driver H-bridge yang membalik polaritas motor untuk mengubah arah. ESP32 mengatur pin arah dan sinyal enable PWM. Duty cycle PWM mengatur daya rata-rata motor, tetapi bukan pengukuran RPM.')
table(['Kendali','Informasi yang dibutuhkan','Makna pada proyek'],[
('Open-loop PWM','Perintah duty cycle saja','Motor bergerak tanpa pembacaan kecepatan aktual; cocok untuk prototipe awal.'),
('PID kecepatan','Target RPM dan RPM terukur, biasanya dari encoder','Belum diterapkan karena proyek belum memakai encoder roda.'),
('Koreksi arah dari IMU','Yaw/yaw-rate sebagai umpan balik','Dapat menstabilkan arah, tetapi tidak mengukur RPM atau jarak tempuh.')], [3.2,5.2,7.2])
para('Dua modul L298N digunakan pada contoh wiring: satu kanal H-bridge per motor. Periksa arus stall motor dan kemampuan termal driver. Jangan menyimpulkan kecepatan motor dari nilai PWM saja; beban, baterai, dan gesekan mengubah respons.')
heading('2.3 IMU: Gyroscope dan Accelerometer',2)
para('IMU mengukur percepatan linear dan kecepatan sudut. Gyroscope pada sumbu vertikal memberi yaw-rate, yaitu laju putar robot. Mengintegrasikan yaw-rate menghasilkan perubahan sudut, tetapi bias kecil terakumulasi sebagai drift. Accelerometer mengukur percepatan termasuk gravitasi; orientasi roll/pitch dapat diperkirakan dengan menggabungkan accelerometer dan gyro.')
formula('ψ(t) ≈ ψ(0) + ∫ ωz(t) dt')
para('Persamaan ini menjelaskan perubahan yaw relatif, bukan heading absolut tanpa batas. Posisi dari IMU memerlukan integrasi percepatan dua kali; offset kecil pada accelerometer cepat menghasilkan kesalahan posisi besar. Riset odometri mobile robot menggabungkan data IMU dengan encoder roda untuk menekan error dan dampak slip (Kim et al., 2023; Sungkono et al., 2023). Proyek ini belum memiliki encoder, sehingga posisi X/Y hardware tidak diklaim tersedia.')
heading('2.4 Ultrasonic dan Pengukuran Jarak',2)
figure(FIG/'ultrasonic-depan.png','Gambar 2. Sensor depan hanya mengamati area yang berada di dalam berkas pengukuran.',5.8)
para('Sensor trigger/echo mengirim gelombang suara dan mengukur waktu pulang-pergi pantulan. Perkiraan jarak dihitung dengan d = cΔt/2, dengan c kecepatan suara dan Δt waktu echo. Faktor 1/2 diperlukan karena gelombang menempuh lintasan pergi dan kembali.')
formula('d = c × Δt / 2')
para('Pembacaan bergantung pada sudut dan karakter permukaan objek, kondisi lingkungan, serta waktu timeout. Sensor tunggal di depan tidak mengawasi sisi atau belakang. Studi anti-tabrak berbasis ultrasonic menunjukkan sensor jarak dapat dipakai sebagai masukan perintah stop/move pada robot, tetapi kinerja hasil studi tertentu tidak dapat langsung dianggap sebagai jaminan untuk chassis ini (Yanmida et al., 2023).')
heading('2.5 ROS 2, micro-ROS, Gazebo, dan RViz2',2)
para('ROS 2 menghubungkan program melalui node dan topic. Publisher mengirim pesan, subscriber menerima pesan. `geometry_msgs/msg/Twist` memuat komponen kecepatan linear dan angular; proyek memakai linear.x untuk maju/mundur dan angular.z untuk belok. micro-ROS membawa konsep ROS 2 ke mikrokontroler dan menggunakan agent sebagai penghubung ke jaringan ROS 2. Penjadwalan callback dan latensi komunikasi perlu diperhatikan pada sistem embedded (Wang et al., 2024).')
para('Gazebo Sim menjalankan fisika, model, sensor, dan world. RViz2 memvisualisasikan model robot, TF, dan topic ROS; ia bukan simulator fisika. Pada workspace ini data Gazebo masih berada di Gazebo Transport karena ros_gz bridge belum tersedia. Karena itu Gazebo dipakai untuk pose dinamis, sedangkan RViz2 menampilkan URDF secara terpisah.')
doc.add_page_break()

# Chapter III
heading('BAB III. PERANCANGAN SISTEM',1)
heading('3.1 Arsitektur Sistem',2)
figure(FIG/'arsitektur-sistem.png','Gambar 3. Alur perangkat keras yang direncanakan. Sensor memberi umpan balik ke ESP32.',6.2)
para('Pada implementasi hardware, komputer atau remote mengirim target gerak melalui Wi-Fi kepada ESP32. micro-ROS Agent berjalan di komputer. ESP32 menerjemahkan target menjadi arah dan duty cycle PWM. L298N mengalirkan daya ke motor. ESP32 membaca IMU dan ultrasonic secara lokal. Pembagian ini memisahkan perintah tingkat tinggi dari kendali pin hardware (Macenski et al., 2022; Stadnik & Wymysłowski, 2024).')
heading('3.2 Konversi Perintah Gerak',2)
para('Firmware menerima komponen v = linear.x dan ω = angular.z. Dengan B sebagai jarak antar sisi roda, perintah sisi dihitung dari vL = v − ωB/2 dan vR = v + ωB/2. Nilai tersebut kemudian dinormalisasi terhadap batas rancangan dan dipetakan ke duty cycle. Pemetaan ini open-loop; nilai linear pada pesan bukan jaminan kecepatan aktual.')
table(['Perintah','Hasil ideal','Arah motor sisi'],[
('v > 0, ω = 0','Maju lurus','Kiri dan kanan maju dengan duty mirip'),
('v < 0, ω = 0','Mundur lurus','Kiri dan kanan mundur'),
('v = 0, ω > 0','Putar kiri di tempat','Kiri mundur, kanan maju'),
('v = 0, ω < 0','Putar kanan di tempat','Kiri maju, kanan mundur')],[3.0,4.2,8.4])
heading('3.3 Logika Interlock Ultrasonic',2)
para('Interlock menolak gerak maju jika jarak ≤0,55 m atau data sensor lebih lama dari timeout. Perintah stop tidak memerlukan PID: firmware cukup menurunkan enable PWM ke nol dan menonaktifkan arah. Mundur dan belok tetap dibolehkan dalam versi satu sensor karena sensor menghadap ke depan. Artinya, robot masih dapat bergerak mundur menuju rintangan; penambahan sensor atau aturan perilaku diperlukan untuk cakupan yang lebih luas.')
table(['Kondisi','Tindakan firmware/simulasi'],[
('Range valid dan > 0,55 m','Perintah maju boleh diteruskan.'),
('Range ≤ 0,55 m','Komponen maju dibuat nol; operator dapat berhenti atau bermanuver.'),
('Range stale/tidak ada data','Gerak maju diblokir sampai data valid kembali.'),
('Tidak ada cmd_vel > 500 ms','Motor berhenti melalui watchdog perintah.')],[4.2,11.4])
callout('Ambang bukan angka universal', 'Nilai 0,55 m adalah parameter awal prototipe. Pada hardware, ukur jarak berhenti pada kecepatan dan beban nyata, lalu tambahkan margin terhadap variasi sensor dan waktu respons.')
heading('3.4 Peran IMU pada versi ini',2)
para('IMU dipakai untuk menerbitkan percepatan, kecepatan sudut, dan orientasi. Data yaw dapat dipakai pada tahap berikutnya untuk mengukur putaran atau membantu koreksi heading. Versi sekarang tidak memakai yaw untuk menutup loop kecepatan motor, dan tidak menghitung posisi X/Y dari integrasi IMU.')
heading('3.5 Antarmuka pesan',2)
table(['Pengirim → penerima','Topic / pesan','Fungsi dan batas'],[
('Teleop ROS 2 → ESP32','`/cmd_vel` · Twist','Meminta kecepatan linear.x dan angular.z; watchdog 500 ms.'),
('ESP32 → host ROS 2','`/imu/data` · Imu','Percepatan, kecepatan sudut, orientasi; yaw dapat drift.'),
('ESP32 → host ROS 2','`/ultrasonic/range` · Range','Jarak satu sensor depan; interlock maju dijalankan lokal.'),
('Teleop simulasi → Gazebo','`/safe_cmd_vel` · gz.msgs.Twist','Interlock teleop mengubah maju menjadi nol jika dekat/stale.'),
('Gazebo → Gazebo Transport','`/model/even_robot/odometry`','Pose simulasi roda; belum menjadi topic ROS di environment ini.')],[4.4,5.0,6.6])
heading('3.6 Batas keselamatan dan komunikasi',2)
para('Perintah Wi-Fi dapat terlambat atau terputus. Karena itu firmware menghentikan motor setelah tidak menerima perintah selama 500 ms. Sensor ultrasonic dan pemeriksaan ambang berada di ESP32, bukan menunggu keputusan komputer. Satu sensor hanya mengawasi sisi depan; belok tajam, mundur, atau sudut mati tetap memerlukan perhatian operator. Model simulasi menguji logika awal, bukan sertifikasi keselamatan.')
doc.add_page_break()

# Chapter IV
heading('BAB IV. PERANGKAT KERAS DAN WIRING',1)
heading('4.1 Daftar Komponen',2)
table(['Komponen','Jumlah','Fungsi / catatan'],[
('Board ESP32','1','Wi-Fi, GPIO, PWM LEDC, I²C.'),
('L298N dual H-bridge','2','Satu kanal untuk setiap motor; periksa arus stall.'),
('Motor DC ber-gear dan roda','4','Dipasangkan menjadi sisi kiri dan kanan; belum menggunakan encoder.'),
('IMU MPU','1','Contoh firmware memakai register kompatibel MPU6050, alamat 0x68.'),
('Ultrasonic trigger/echo','1','Menghadap depan; contoh kelas HC-SR04.'),
('Catu motor dan regulator','Sesuai desain','Tentukan setelah tegangan dan arus motor diketahui.'),
('Pembagi tegangan / level shifter','1','Untuk Echo 5 V sebelum masuk GPIO ESP32.')],[4.1,1.8,9.7])
heading('4.2 Skema Konseptual',2)
figure(FIG/'wiring-konseptual.png','Gambar 4. Diagram blok wiring. Untuk pin individual, ikuti tabel berikut dan file firmware.',6.3)
heading('4.3 Pemetaan Pin Contoh',2)
table(['Bagian','Enable/PWM','Input arah','Koneksi lain'],[
('Motor kiri depan','ENA → GPIO 25','IN1 → 26, IN2 → 27','OUT1/OUT2 ke motor'),
('Motor kiri belakang','ENB → GPIO 14','IN3 → 16, IN4 → 17','OUT3/OUT4 ke motor'),
('Motor kanan depan','ENA → GPIO 32','IN1 → 33, IN2 → 18','OUT1/OUT2 ke motor'),
('Motor kanan belakang','ENB → GPIO 19','IN3 → 23, IN4 → 13','OUT3/OUT4 ke motor'),
('IMU MPU','—','—','SDA 21, SCL 22, VCC sesuai modul'),
('Ultrasonic','—','TRIG 4, ECHO 35','Echo 5 V diturunkan ke 3,3 V')],[3.7,3.1,4.0,5.0])
para('Pin adalah contoh dari firmware workspace dan harus dicocokkan dengan revisi board. Lepas jumper ENA/ENB jika enable dikendalikan PWM. Dua modul dipakai agar tiap motor mendapat satu kanal; jangan menggandakan motor paralel tanpa mengecek arus kanal.')
heading('4.4 Catu Daya dan Ground',2)
for x in [
    'Motor mengambil daya dari supply motor, bukan dari pin 3V3 ESP32.',
    'Hubungkan ground ESP32, kedua L298N, IMU, ultrasonic, dan negatif supply motor.',
    'GPIO ESP32 berlogika 3,3 V. Echo sensor 5 V tidak boleh langsung terhubung ke GPIO; gunakan divider atau level shifter.',
    'Periksa tegangan supply modul IMU dan kondisi pull-up I²C agar SDA/SCL tidak tertarik ke 5 V.',
    'Periksa arus stall motor dan panas L298N. Sediakan pemutus daya yang mudah dijangkau.'
]: bullet(x)
callout('Sebelum uji', 'Lakukan uji arah motor dengan roda terangkat dan PWM rendah. Wiring pada modul yang berbeda dapat memiliki label atau jumper berbeda; ikuti datasheet modul yang digunakan.', 'FFF1DF')
doc.add_page_break()

# Chapter V
heading('BAB V. PERANGKAT LUNAK DAN SIMULASI',1)
heading('5.1 Build Workspace',2)
para('Perintah berikut berlaku untuk workspace ROS 2 Humble di Linux yang sudah memiliki Gazebo Sim dan paket dependensi:')
for line in ['source /opt/ros/humble/setup.bash','cd ~/even-robot','colcon build --symlink-install','source install/setup.bash']:
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(.5); p.paragraph_format.space_after=Pt(1)
    r=p.add_run(line); r.font.name='Liberation Mono'; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(NAVY.replace('#',''))
heading('5.2 Menjalankan Gazebo dan Teleop',2)
para('Di terminal pertama jalankan Gazebo:')
p=doc.add_paragraph(); r=p.add_run('ros2 launch even_robot_description simulation.launch.py'); r.font.name='Liberation Mono'; r.font.size=Pt(9)
para('Di terminal kedua, jalankan kendali WASD:')
p=doc.add_paragraph(); r=p.add_run('ros2 run even_robot_description teleop_wasd.py'); r.font.name='Liberation Mono'; r.font.size=Pt(9)
table(['Tombol','Aksi'],[('W','Maju; diblokir jika ultrasonic depan terlalu dekat.'),('S','Mundur.'),('A / D','Putar kiri / kanan.'),('Space / X','Berhenti.'),('Q','Keluar dan mengirim perintah berhenti.')],[3.5,12.3])
para('Setiap tombol menetapkan perintah yang bertahan sampai tombol lain ditekan. Teleop membaca Gazebo Transport secara langsung dan menerbitkan `/safe_cmd_vel`; plugin DiffDrive menerima topic tersebut. Safety interlock yang diuji berlaku pada jalur teleop ini.')
heading('5.3 Topic Sensor dan Odometri Gazebo',2)
table(['Topic Gazebo','Isi','Cara melihat'],[
('/imu/data','orientasi, kecepatan sudut, percepatan','gz topic -e -t /imu/data'),
('/ultrasonic/range','LaserScan satu ray sebagai pendekatan ultrasonic','gz topic -e -t /ultrasonic/range'),
('/model/even_robot/odometry','pose dan twist simulasi roda','gz topic -e -t /model/even_robot/odometry')],[4.2,6.8,5.0])
para('Nilai pose.position pada odometri berasal dari model differential drive Gazebo, bukan hasil pengukuran IMU. ROS 2 dan Gazebo belum dihubungkan dengan ros_gz bridge pada environment ini. RViz2 dijalankan terpisah untuk melihat model URDF; gunakan jendela Gazebo untuk melihat robot bergerak di labirin.')
heading('5.4 Firmware micro-ROS',2)
para('Sketch berada di `firmware/esp32/esp32_robot.ino`. Firmware menerima `geometry_msgs/msg/Twist` dari `/cmd_vel`, lalu menerbitkan `/imu/data` dan `/ultrasonic/range`. Sebelum upload, salin `secrets.h.example` menjadi `secrets.h`, isi Wi-Fi dan IP komputer agent, serta pastikan versi Arduino-ESP32 core, library micro_ros_arduino, pin board, dan chip IMU cocok.')
para('Komputer ROS 2 menjalankan micro-ROS Agent UDP pada port yang sama dengan firmware. Perintah percobaan dapat dikirim dengan `ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}}" -r 10`. Firmware menghentikan motor setelah 500 ms tanpa perintah baru. Kompilasi firmware belum diverifikasi terhadap board fisik tertentu.')
doc.add_page_break()

# Chapter VI
heading('BAB VI. KEGIATAN PRAKTIKUM',1)
heading('Praktikum 1 — Menjalankan Robot di Labirin',2)
para('Tujuan: mengenali model, orientasi sumbu, gerak differential drive, dan respons keyboard.')
para('Alat: workspace Even Robot, ROS 2 Humble, Gazebo Sim, terminal.')
reset_numbering()
for x in [
    'Build workspace dan source install/setup.bash.',
    'Jalankan simulation.launch.py; pastikan robot dan dinding labirin terlihat.',
    'Jalankan teleop_wasd.py pada terminal lain.',
    'Tekan W singkat, lalu X. Catat perubahan gerak dan arah maju robot.',
    'Tekan A atau D; amati arah rotasi dan bandingkan dengan sumbu z positif pada model.',
    'Ulangi dengan S. Catat bahwa sensor depan tidak mengawasi arah mundur.'
]: numbered(x)
table(['Perintah','Arah gerak yang terlihat','Catatan'],[('W','',''),('S','',''),('A','',''),('D','','')],[3.0,6.0,7.0])

heading('Praktikum 2 — Mengamati Ultrasonic dan Interlock',2)
para('Tujuan: melihat perubahan pembacaan range dan membedakan ambang simulasi dari jaminan collision-free.')
reset_numbering()
for x in [
    'Buka `gz topic -e -t /ultrasonic/range` di terminal.',
    'Pastikan sensor menghadap ke depan robot dan pembacaan berubah saat robot mendekati dinding.',
    'Dorong robot dengan W secara bertahap. Catat range saat gerak maju berhenti.',
    'Tekan X, lalu gunakan A/D atau S untuk menjauh. Ingat: side/reverse tidak dilindungi sensor depan.',
    'Hentikan teleop lalu jalankan ulang untuk mengamati fail-safe ketika data sensor belum tersedia.'
]: numbered(x)
table(['Waktu / kondisi','Range (m)','Maju diizinkan?','Posisi Gazebo bila dicatat'],[('Awal','','',''),('Mendekati ambang','','',''),('Saat berhenti otomatis','','',''),('Setelah menjauh','','','')],[4.0,3.0,4.0,5.0])

heading('Praktikum 3 — Membaca IMU',2)
para('Tujuan: mengenali orientasi, angular velocity, percepatan gravitasi, dan drift yaw.')
reset_numbering()
for x in [
    'Jalankan `gz topic -e -t /imu/data`.',
    'Saat robot diam, catat angular velocity dan linear acceleration selama beberapa detik.',
    'Putar robot perlahan di tempat lalu berhenti; amati perubahan kecepatan sudut z dan orientasi.',
    'Bandingkan yaw setelah robot kembali menghadap arah awal. Selisih kecil dapat berasal dari drift/noise model.',
    'Jangan menafsirkan data ini sebagai koordinat X/Y absolut.'
]: numbered(x)
table(['Keadaan','Angular velocity z','Yaw/orientasi','Pengamatan'],[('Diam','','',''),('Rotasi kiri','','',''),('Rotasi kanan','','','')],[3.0,4.0,4.0,5.0])

heading('Praktikum 4 — Wiring dan Uji Hardware',2)
callout('Kerjakan tanpa catu motor terlebih dahulu', 'Tinjau diagram pin pada Bab IV dan dokumen wiring. Validasi kontinuitas ground dan level ECHO sebelum menyambungkan ESP32.', 'FFF1DF')
reset_numbering()
for x in [
    'Cocokkan tulisan chip IMU dan alamat I²C dengan asumsi firmware. Jangan upload jika chip tidak sesuai register.',
    'Dengan roda terangkat, uji ESP32 dan pembacaan IMU terlebih dahulu.',
    'Hubungkan satu motor melalui L298N, lalu uji arah pada PWM rendah. Ulangi tiap motor.',
    'Set `invert` untuk motor yang terpasang terbalik; setelah itu uji gerak sisi kiri/kanan.',
    'Uji stop ultrasonic dan timeout micro-ROS sebelum robot diletakkan di lantai.'
]: numbered(x)
heading('Lembar pencatatan hardware',3)
table(['Parameter uji','Nilai / hasil'],[
('Tipe board ESP32 dan versi core',''),
('Identitas IMU / alamat I²C',''),
('Tegangan supply motor saat uji',''),
('PWM awal motor kiri / kanan',''),
('Arah setiap motor sudah benar?',''),
('Range saat interlock menghentikan maju',''),
('Motor stop saat publisher putus (< 500 ms)?','')],[8.0,8.0])
doc.add_page_break()

# Chapter VII
heading('BAB VII. PENGUJIAN DAN EVALUASI',1)
heading('7.1 Matriks Uji Fungsional',2)
table(['ID','Skenario','Hasil yang diharapkan','Status / catatan'],[
('T1','Tidak ada cmd_vel lebih dari 500 ms','Motor berhenti.' ,''),
('T2','Range depan > 0,55 m dan W ditekan','Gerak maju diizinkan.' ,''),
('T3','Range depan ≤ 0,55 m dan W ditekan','Komponen maju dihentikan.' ,''),
('T4','Data range stale saat W ditekan','Gerak maju diblokir.' ,''),
('T5','Perintah mundur ketika obstacle di depan','Versi satu sensor tidak mencegah mundur; catat sebagai batas.' ,''),
('T6','IMU diam lalu robot diputar','Gyro z berubah mengikuti arah rotasi.' ,''),
('T7','Tautan Wi-Fi/agent terputus','Perintah berhenti melalui timeout; verifikasi hardware.')],[1.1,5.2,6.1,3.6])
heading('7.2 Besaran yang Dicatat',2)
for x in [
    'Jarak sensor ketika perintah maju ditolak.',
    'Waktu antara pembacaan mendekati ambang dan motor berhenti.',
    'Jarak fisik robot setelah perintah stop diterima.',
    'Persentase keberhasilan deteksi untuk beberapa jarak dan posisi obstacle.',
    'Bias gyro saat diam dan perubahan yaw setelah satu putaran penuh.'
]: bullet(x)
para('Untuk robot fisik, ukur beberapa pengulangan dengan kecepatan, tegangan baterai, jenis permukaan, dan beban yang dicatat. Jangan memakai satu hasil simulasi sebagai bukti bahwa robot fisik tidak akan bertabrakan. Efektivitas sensor ultrasonic dipengaruhi material dan geometri target; hasil penelitian satu platform tidak otomatis berlaku pada platform lain (Yanmida et al., 2023).')
heading('7.3 Penilaian Praktik',2)
table(['Aspek','Bobot','Kriteria'],[
('Pemahaman arsitektur','20%','Dapat menjelaskan alur command, motor, IMU, dan ultrasonic.'),
('Wiring dan keselamatan','25%','Ground benar, ECHO aman, power motor sesuai, uji roda terangkat.'),
('Pengoperasian simulasi','20%','Build, launch, dan teleop berjalan; data sensor diamati.'),
('Pengujian interlock','25%','Mencatat range/stop dan menguji kondisi sensor stale serta timeout.'),
('Analisis hasil','10%','Memisahkan data simulasi, estimasi posisi, dan batas perangkat keras.')],[4.0,2.3,9.7])
doc.add_page_break()

# Chapter VIII
heading('BAB VIII. PENUTUP DAN PENGEMBANGAN',1)
para('Proyek ini memberi jalur belajar dari model mobile robot sampai firmware mikrokontroler. Simulasi digunakan untuk memahami orientasi roda, data sensor, teleop, dan interlock. Hardware membawa persoalan tambahan: arus motor, drop tegangan L298N, variasi PWM, noise, mounting sensor, jaringan, dan perbedaan antara model dan kondisi nyata.')
heading('Langkah Pengembangan yang Disarankan',2)
reset_numbering()
for x in [
    'Verifikasi tipe chip IMU yang sebenarnya dan sesuaikan driver register serta alamat I²C.',
    'Pilih board ESP32 dan uji kompilasi micro_ros_arduino dengan versi core yang ditetapkan.',
    'Uji satu motor/kanal, ukur PWM minimum, arus, suhu driver, dan arah gerak.',
    'Tambahkan encoder jika dibutuhkan odometri roda dan kendali RPM tertutup.',
    'Kalibrasi IMU saat diam; bila butuh heading absolut, pertimbangkan magnetometer dan gangguan magnetik motor.',
    'Jalankan interlock lokal ESP32, termasuk timeout perintah, validitas sensor, dan mekanisme stop manual.',
    'Tambahkan ros_gz bridge atau node bridge teruji agar pose dan sensor Gazebo dapat divisualisasikan sebagai topic ROS di RViz2.'
]: numbered(x)
callout('Kesimpulan teknis', 'L298N menjalankan arah dan daya motor; tanpa encoder, kendali motor tetap open-loop. IMU berguna untuk rotasi/orientasi, bukan posisi absolut. Satu ultrasonic depan dapat menjadi interlock gerak maju, tetapi bukan perlindungan menyeluruh di semua arah.')
doc.add_page_break()

# Glossary and exercises
heading('GLOSARIUM',1)
table(['Istilah','Arti dalam modul'],[
('Accelerometer','Sensor percepatan; juga membaca komponen gravitasi.'),
('Agent micro-ROS','Program pada host yang menghubungkan client micro-ROS dengan ROS 2.'),
('Differential drive','Gerak robot dengan mengatur kecepatan sisi kiri dan kanan.'),
('Drift','Kesalahan estimasi yang bertambah seiring waktu.'),
('Encoder','Sensor putaran untuk menghitung gerak/kecepatan roda.'),
('Gyroscope','Sensor kecepatan sudut.'),
('IMU','Unit pengukuran inersia; umumnya gabungan accelerometer dan gyroscope.'),
('Interlock','Aturan lokal yang menahan aksi bila syarat tertentu terpenuhi.'),
('Odometri','Estimasi gerak relatif dari sensor gerak, biasanya encoder roda.'),
('Open-loop','Kendali tanpa mengukur hasil kecepatan aktual.'),
('PWM','Pulse-width modulation; pengaturan duty cycle sinyal kendali.'),
('ROS topic','Kanal komunikasi bertipe pesan antara publisher dan subscriber.'),
('Yaw','Sudut hadap terhadap sumbu vertikal.'),
('ECHO timeout','Batas waktu menunggu pantulan ultrasonic.')],[3.8,12.2])
heading('LATIHAN DAN KUNCI JAWABAN',1)
reset_numbering()
for q in [
    'Sisi kiri dan kanan robot memiliki kecepatan sama. Apa gerak ideal robot?',
    'Mengapa PWM 50% tidak selalu menghasilkan setengah RPM maksimum?',
    'Data apa yang diperlukan untuk PID kecepatan motor?',
    'Mengapa integrasi gyro menghasilkan drift yaw?',
    'Apakah IMU saja memberikan posisi X/Y absolut? Jelaskan.',
    'Apa fungsi faktor 1/2 pada rumus jarak ultrasonic?',
    'Apa yang terjadi pada perintah maju ketika range stale di firmware contoh?',
    'Mengapa Echo 5 V perlu diturunkan sebelum ke GPIO ESP32?',
    'Apa perbedaan Gazebo Sim dan RViz2?',
    'Sebutkan dua batas keselamatan pada robot dengan satu ultrasonic depan.'
]: numbered(q)
heading('Kunci ringkas',2)
reset_numbering()
for a in [
    'Robot bergerak lurus jika kondisi roda, beban, dan traksi seimbang.',
    'Motor memiliki dead zone, beban, tegangan, dan karakteristik yang tidak linier.',
    'Target RPM dan RPM aktual yang diukur, misalnya dari encoder.',
    'Bias gyro terintegrasi terus dan menumpuk sebagai kesalahan sudut.',
    'Tidak. Posisi dari akselerasi terintegrasi akan cepat drift; diperlukan sumber lain untuk membatasi error.',
    'Waktu yang diukur adalah perjalanan pulang-pergi gelombang.',
    'Gerak maju diblokir; mundur/putar masih dapat diizinkan oleh aturan satu sensor.',
    'GPIO ESP32 berlogika 3,3 V dan dapat rusak oleh sinyal 5 V.',
    'Gazebo menjalankan simulasi fisika/sensor; RViz2 memvisualisasikan model dan data ROS.',
    'Area sisi/belakang tidak terdeteksi; karakter permukaan dan timeout juga memengaruhi hasil.'
]: numbered(a)
doc.add_page_break()

# References — APA-style, no URL or DOI per request.
heading('DAFTAR PUSTAKA',1)
para('Artikel jurnal yang dirujuk terbit pada 2022–2024, masih dalam rentang lima tahun terakhir untuk edisi modul 2026. Entri mengikuti unsur APA edisi ke-7; DOI dan URL tidak ditampilkan sesuai permintaan.')
references=[
('Ferreira, M., Moreira, L., & Lopes, A. (2023). Differential drive kinematics and odometry for a mobile robot using TwinCAT. ', 'Electronic Research Archive', ', 31(4), 1789–1803.'),
('Kim, M., Jang, K., & Park, J. (2023). Learning-based inertial-wheel odometry for a mobile robot. ', 'Journal of Korea Robotics Society', ', 18(4), 427–435.'),
('Macenski, S., Foote, T., Gerkey, B., Lalancette, C., & Woodall, W. (2022). Robot operating system 2: Design, architecture, and uses in the wild. ', 'Science Robotics', ', 7(66), eabm6074.'),
('Stadnik, B., & Wymysłowski, A. (2024). Overview analysis of micro-ROS system as an embedded solution for microcontrollers in automatics and robotics applications. ', 'Przegląd Elektrotechniczny', ', 2024(12), 217.'),
('Sungkono, S., Al Azhar, G., Kusuma, A. C., & Izza, S. (2023). Differential drive mobile robot motion accuracy improvement with odometry-compass sensor fusion implementation. ', 'ELKHA: Jurnal Teknik Elektro', ', 15(1), 24–31.'),
('Wang, Z., Liu, S., Ji, D., & Yi, W. (2024). Improving real-time performance of micro-ROS with priority-driven chain-aware scheduling. ', 'Electronics', ', 13(9), Article 1658.'),
('Yanmida, D. Z., Imam, A. S., & Alim, S. A. (2023). Obstacle detection and anti-collision robot using ultrasonic sensor. ', 'Elektrika: Journal of Electrical Engineering', ', 22(1), 11–14.'),
]
for lead, journal, details in references:
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(1.0); p.paragraph_format.first_line_indent=Cm(-1.0); p.paragraph_format.space_after=Pt(8)
    p.add_run(lead)
    run=p.add_run(journal); run.italic=True
    p.add_run(details)

# Metadata
doc.core_properties.title='Modul Pembelajaran Robot Mobile 4 Roda Berbasis ESP32'
doc.core_properties.subject='ESP32, L298N, IMU MPU, ultrasonic, micro-ROS, ROS 2, Gazebo'
doc.core_properties.author='UKM Robotika Telkom University Surabaya'
doc.core_properties.keywords='modul, robot mobile, ESP32, micro-ROS, Gazebo, IMU, ultrasonic'

doc.save(OUT)
print(OUT)
