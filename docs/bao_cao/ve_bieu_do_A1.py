from pathlib import Path
import csv,statistics as st
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
pdfmetrics.registerFont(TTFont('Roman','C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('Dam','C:/Windows/Fonts/timesbd.ttf'))
r=Path('du_lieu_A1')
rows=list(csv.DictReader((r/'raw.csv').open()))
cpu={p:{int(t['repeat']):float(t['total_ms']) for t in rows if t['backend']=='threads' and int(t['p'])==p and t['n']=='16000000'} for p in (1,2,4,8,14)}
blue='#153D76'; red='#a33924'; black='#151515'; gray='#c3c8d1'
def line(a,b,x,y,color=gray,w=.5):
 c.setStrokeColor(HexColor(color)); c.setLineWidth(w); c.line(a,b,x,y)
def txt(x,y,t,align='c',col=black,font='Roman',size=12):
 c.setFillColor(HexColor(col)); c.setFont(font,size)
 {'c':c.drawCentredString,'l':c.drawString,'r':c.drawRightString}[align](x,y,str(t))
def num(x,s=2):return f'{x:.{s}f}'.replace('.',',').replace('-', '−')
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col)); c.rect(x,y,w,h,stroke=0,fill=1)
def new(name,height):
 global c
 c=Canvas(name+'.pdf',pagesize=(422,height)); c.setTitle('Tính toán song song – Nhóm 99'); c.setAuthor('Nhóm 99')
new('openmp',204)
Y=lambda t:28+14.7*t
for t in range(0,11,2):
 line(34,Y(t),412,Y(t),black if not t else gray)
 txt(25,Y(t)-4,t,'r')
txt(7,186,'Thời gian (ms)','l',font='Dam')
txt(410,186,'Trung vị và khoảng tứ phân vị','r')
for ix,(p,d) in enumerate(cpu.items()):
 a,b,z=st.quantiles(d.values(),n=4,method='inclusive')
 x=75+ix*74
 line(x,Y(a),x,Y(z),blue,1.45)
 for t in [a,z]:line(x-8,Y(t),x+8,Y(t),blue,1.45)
 rect(x-3,Y(b)-3,6,6,blue)
 txt(x,Y(z)+6,num(b,3),col=blue,font='Dam')
 txt(x,10,f'{p} luồng')
c.save()
new('chenhlech',202)
Y=lambda t:19+(t+6)*19.4
for t in [-6,-4,-2,0,2]:
 line(32,Y(t),419,Y(t),black if not t else gray,.85 if not t else .45)
 txt(24,Y(t)-4,str(t).replace('-','−'),'r')
txt(2,186,'Chênh lệch (ms)','l',font='Dam')
txt(412,186,'Số thứ tự lượt đo từ 1 đến 15','r')
for j in range(1,16):
 v=cpu[8][j]-cpu[4][j];x=45+(j-1)*25.5
 rect(x-7,Y(0),14,v*19.4,blue if v>0 else red)
 txt(x,4,j)
 if j==3: txt(x+11,Y(v),num(v,3),'l',red,'Dam')
txt(401,72,'8 luồng nhanh hơn','r',red,'Dam')
txt(401,162,'4 luồng nhanh hơn','r',blue,'Dam')
c.save()
new('toanbo',149)
X=lambda t:122+12.4*t
for t in range(0,21,5):
 line(X(t),25,X(t),123)
 txt(X(t),9,t)
txt(412,9,'ms','r')
txt(4,132,'Thời gian cho một tích vô hướng khi dữ liệu ở RAM','l',font='Dam')
for j,(k,v) in enumerate([('C++ tuần tự',8.3982),('OpenMP, 4 luồng',4.5919),('GPU, toàn bộ',19.3598)]):
 y=104-31*j
 rect(122,y-8,X(v)-122,16,[black,blue,red][j])
 txt(113,y-4,k,'r');txt(X(v)+4,y-4,num(v,4),'l',font='Dam')
c.save()
print('OK')

