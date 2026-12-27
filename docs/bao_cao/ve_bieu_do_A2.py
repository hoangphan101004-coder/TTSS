# Vẽ ba biểu đồ của chương 2 từ thư mục du_lieu_A2.
# Cần Python 3 và PyMuPDF (pip install pymupdf), phông Times New Roman có sẵn trên Windows.
from pathlib import Path
import csv,statistics as st
import pymupdf
goc=Path(__file__).resolve().parent
r=goc/'du_lieu_A2'
phong={'Roman':'C:/Windows/Fonts/times.ttf','Dam':'C:/Windows/Fonts/timesbd.ttf'}
do={k:pymupdf.Font(fontfile=v) for k,v in phong.items()}
blue='#153D76'; red='#a33924'; black='#151515'; gray='#c3c8d1'
mau=lambda h:tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def new(w,h):
 global doc,c,H
 doc=pymupdf.open(); c=doc.new_page(width=w,height=h); H=h
def save(ten):
 doc.set_metadata({'title':'Tính toán song song – Nhóm 99','author':'Nhóm 99'})
 doc.subset_fonts(); doc.save(goc/(ten+'.pdf'),garbage=4,deflate=True)
def line(a,b,x,y,color=gray,w=.5,net=None):
 c.draw_line((a,H-b),(x,H-y),color=mau(color),width=w,dashes=net)
def txt(x,y,t,align='c',col=black,font='Roman',size=12):
 d=do[font].text_length(str(t),size)
 c.insert_text((x-{'c':d/2,'l':0,'r':d}[align],H-y),str(t),fontname=font,fontfile=phong[font],fontsize=size,color=mau(col))
def rect(x,y,w,h,col):
 c.draw_rect(pymupdf.Rect(x,H-y-h,x+w,H-y),color=None,fill=mau(col))
def num(x,s=2):return f'{x:.{s}f}'.replace('.',',')

# Hình 2.1: hệ số tăng tốc theo số luồng
luong=[(int(d['threads']),float(d['speedup'])) for d in csv.DictReader((r/'summary.csv').open()) if d['threads']!='serial']
new(422,214)
X=lambda p:34+p*18.3; Y=lambda s:28+s*16.2
for t in range(0,11,2):
 line(34,Y(t),412,Y(t),black if not t else gray); txt(26,Y(t)-4,t,'r')
txt(7,200,'Hệ số tăng tốc','l',font='Dam'); txt(410,200,'Một triệu ứng viên, mốc là bản tuần tự','r')
line(X(0),Y(0),X(10),Y(10),'#5b6472',1,'[4 3] 0'); txt(X(8.1),Y(9.05),'Lý tưởng S = p','r')
for (a,b),(x,y) in zip(luong,luong[1:]): line(X(a),Y(b),X(x),Y(y),blue,1.45)
for p,s in luong:
 rect(X(p)-3,Y(s)-3,6,6,blue)
 trai=p<=2
 txt(X(p)+(7 if trai else 0),Y(s)-(9 if trai else 16),num(s),'l' if trai else 'c',blue,'Dam')
 txt(X(p),12,p)
save('a2_tangtoc')

# Số liệu từng lượt của lần đo thứ nhất trên máy i7-1255U
do_luot={}
for d in csv.DictReader((r/'phuong_an'/'lan1.csv').open()):
 if not d['run'].startswith('warmup'): do_luot.setdefault((d['variant'],int(d['threads'])),[]).append(float(d['ms']))

# Hình 2.2: các phương án cài đặt với 8 luồng
new(422,218)
X=lambda t:138+t*.83
for t in range(0,301,50):
 line(X(t),25,X(t),194); txt(X(t),9,t)
txt(4,203,'Trung vị (ms), vạch ngang là khoảng từ nhỏ nhất đến lớn nhất','l',font='Dam')
ds=[('Tuần tự',('tuan_tu',1),black),('static',('static',8),blue),('dynamic, khối 1.024',('dynamic_1024',8),blue),('guided',('guided',8),blue),
 ('critical khi khớp',('critical_khi_khop',8),blue),('critical mọi vòng',('critical_moi_vong',8),red),('dynamic, khối 1',('dynamic_1',8),red)]
for j,(ten,k,m) in enumerate(ds):
 v=do_luot[k]; y=181-24*j; md=st.median(v)
 rect(X(0),y-7,X(md)-X(0),14,m)
 line(X(min(v)),y,X(max(v)),y,'#8a94a6',1.2)
 for t in (min(v),max(v)): line(X(t),y-4,X(t),y+4,'#8a94a6',1.2)
 txt(130,y-4,ten,'r'); txt(X(max(v))+6,y-4,num(md,1),'l',font='Dam')
save('a2_phuongan')

# Hình 2.3: thời gian đọc tệp và thời gian tìm kiếm
new(422,150)
X=lambda t:78+t*.93
for t in range(0,351,50):
 line(X(t),25,X(t),122); txt(X(t),9,t)
rect(4,133,10,10,red); txt(18,134,'Đọc tệp','l'); rect(78,133,10,10,blue); txt(92,134,'Tìm kiếm','l'); txt(414,134,'Đơn vị ms, số in đậm là tổng','r')
doc_tep=st.median(do_luot['doc_tep',1])
for j,(ten,k) in enumerate([('Tuần tự',('tuan_tu',1)),('4 luồng',('static',4)),('8 luồng',('static',8)),('12 luồng',('static',12))]):
 tim=st.median(do_luot[k]); y=110-24*j
 rect(X(0),y-7,X(doc_tep)-X(0)-1,14,red); rect(X(doc_tep)+1,y-7,X(doc_tep+tim)-X(doc_tep)-1,14,blue)
 txt(70,y-4,ten,'r'); txt(X(doc_tep+tim)+5,y-4,num(doc_tep+tim,1),'l',font='Dam')
save('a2_phamvi')
print('OK')
