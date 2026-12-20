import textwrap
from statistics import median
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

plt.rcParams['pdf.fonttype']=42
ink,teal = '#142F49','#006C6B'

def render(out,m,data,raw):
    ns = sorted(m['sizes'])
    gpu = [r for r in data if r['L']]
    complete = any('E' in r for r in data)
    def ms(r):
        return r['total_ms']['median']
    def best(n):
        return min((r for r in gpu if r['n']==n),key=ms)
    def label(r):
        return f"L={r['L']}, G={r['G']}"
    def textpage(pdf,title,sections):
        fig=plt.figure(figsize=(13.33,7.5))
        fig.text(.06,.90,title,fontsize=24,weight='bold',color=ink)
        y=.78
        for heading,body in sections:
            fig.text(.06,y,heading,color=teal,fontsize=16,weight='bold')
            y-=.061
            for line in textwrap.wrap(body,width=96):
                if y<.09:
                    raise ValueError('check page length')
                fig.text(.06,y,line,fontsize=14,color=ink)
                y-=.049
            y-=.052
        fig.text(.06,.045,f"A1    /    {m['measured_at'][:10]}    /    {m['repeats']} lần mỗi cấu hình    /    {out.name}",fontsize=10,color=teal)
        pdf.savefig(fig)
        plt.close(fig)
    def chart(pdf):
        fig,axes=plt.subplots(1,2,figsize=(13.33,7.5))
        fig.subplots_adjust(left=.08,right=.96,bottom=.16,top=.8,wspace=.27)
        fig.suptitle(f"GPU với N = {ns[-1]:,} phần tử",fontsize=23,color=ink,y=.94)
        for ax,key,title in zip(axes,['total_ms','kernel_ms'],['Tổng thời gian mỗi lượt','Thời gian kernel']):
            for l in sorted({r['L'] for r in gpu}):
                batch=sorted([r for r in gpu if r['L']==l and r['n']==ns[-1]],key=lambda r:r['G'])
                times=[r[key] for r in batch]
                ax.errorbar([str(r['G']) for r in batch],[v['median'] for v in times],
                  yerr=[[v['median']-v['q1'] for v in times],[v['q3']-v['median'] for v in times]],
                  marker='o',capsize=4,label=f'L = {l}')
            ax.set(yscale='log',xlabel='Số nhóm G',ylabel='Thời gian (ms, thang log)',title=title)
            ax.grid(alpha=.2)
            ax.legend()
        fig.text(.08,.055,'Điểm biểu diễn trung vị. Các thanh dọc trải từ tứ phân vị thứ nhất đến tứ phân vị thứ ba.',color=ink)
        fig.savefig(out/'gpu.png',dpi=150)
        pdf.savefig(fig)
        plt.close(fig)
    n=ns[-1]
    b=best(n)
    def pair(l):
        return {int(r['repeat']):float(r['total_ms']) for r in raw if int(r['n'])==n and int(r['L'])==l and int(r['G'])==32}
    x,y=pair(128),pair(256)
    diff=[x[i]-y[i] for i in x]
    intro=[('Câu hỏi','Khi hai vectơ đã nằm trong RAM, thay số luồng mỗi nhóm L và số nhóm G làm thay đổi thời gian nhận kết quả thế nào?'),
           ('Phạm vi',f"{len(raw)} lượt đo trên {len(ns)} kích thước. Mỗi cấu hình có {m['warmups']} lần khởi động. Thứ tự chạy được xáo trộn trong từng vòng."),
           ('Trạng thái','Có đối chứng C++ và OpenMP.' if complete else 'Đây là phiên thử GPU có Python và NumPy để đối chiếu. Chưa có kết quả C++/OpenMP để tính hiệu suất theo luồng CPU.')]
    methods=[('Phân chia','Với W = L × G, luồng t xử lý các chỉ số t + kW nhỏ hơn N. Mỗi phần tử thuộc đúng một lớp dư modulo W.'),
             ('Trao đổi và gom việc','Mỗi luồng tính tổng cục bộ. Cả nhóm đồng bộ ở mỗi tầng cộng theo cây. CPU nhận G tổng riêng rồi gộp bằng math.fsum.'),
             ('Ánh xạ','Mỗi nhóm có L luồng logic. Driver ánh xạ nhóm lên thiết bị. Số nhóm được khởi chạy không cho biết số lõi hoạt động.')]
    result=[(f'N = {v:,}',f"{label(best(v))} có trung vị tổng thấp nhất trong phiên, đạt {ms(best(v)):.4f} ms. IQR bằng {best(v)['total_ms']['iqr']:.4f} ms.") for v in ns]
    details=[('Thành phần thời gian',f"Với {label(b)}, trung vị truyền vào là {b['h2d_ms']['median']:.4f} ms và kernel là {b['kernel_ms']['median']:.4f} ms. Tổng thời gian còn gồm cấp phát, đọc lại, gộp, truy vấn sự kiện và giải phóng."),
             ('So sánh theo từng vòng với G = 32',f"Trung vị của T(128) − T(256) là {median(diff):.4f} ms. L = 128 nhanh hơn trong {sum(d<0 for d in diff)}/{len(diff)} vòng. Kết quả chỉ mô tả phiên đo này."),
             ('Giới hạn','Một máy và một phân phối dữ liệu. Nhiệt độ, trạng thái nguồn và tải nền chưa được kiểm soát. Không dùng các tỷ số với Python để suy ra hiệu suất phần cứng.')]
    env=[('Máy đo',f"{m['cpu']}, {m['physical_cpu_cores']} lõi và {m['logical_cpu_threads']} luồng, RAM {m['ram_bytes']/2**30:.2f} GiB. {m['gpu']['name']}, driver {m['gpu']['driver']}."),
         ('Công cụ',f"{m['os']}, Python {m['python'].split()[0]}, {m['python_compiler']}, NumPy {m['numpy']}, {m['gpu']['opencl_c']}, {m['build_flags']}."),
         ('Kiểm chứng',f"Sinh số nguyên từ −16 đến 16 rồi chia 16. Tích và tổng dùng float64. Đối chiếu với tổng nguyên int64 chia 256. Tạo context và biên dịch mất {m['context_build_ms']:.2f} ms trong lần khởi tạo được ghi nhận.")]
    def scaling(pdf):
        fig,axes=plt.subplots(1,2,figsize=(13.33,7.5))
        fig.subplots_adjust(left=.08,right=.96,bottom=.16,top=.8,wspace=.27)
        fig.suptitle('Tăng tốc và hiệu suất theo số luồng OpenMP',fontsize=22,color=ink,y=.94)
        for size in ns:
            batch=sorted([r for r in data if 'E' in r and r['n']==size],key=lambda r:r['p'])
            workers=[r['p'] for r in batch]
            for ax,key in zip(axes,['S','E']):
                ax.plot(workers,[r[key] for r in batch],marker='o',label=f'N = {size:,}')
        for ax,title in zip(axes,['Tăng tốc S(p)','Hiệu suất E(p)']):
            ax.axhline(1,color='gray',ls=':')
            ax.set(xlabel='Số luồng thực tế',xticks=workers,title=title)
            ax.grid(alpha=.2)
            ax.legend()
        fig.text(.08,.05,'Mốc so sánh là thời gian trung vị của OpenMP một luồng trên cùng bộ dữ liệu.',color=ink)
        fig.savefig(out/'cpu_scaling.png',dpi=160)
        pdf.savefig(fig)
        plt.close(fig)

    if complete:
        intro[0]=('Phan Huy Hoàng · Lập trình tính toán song song',
                  'Tính tổng các tích a[i] × b[i]. Khi dữ liệu đã có trong RAM, so sánh thời gian C++ tuần tự, OpenMP và GPU đến khi nhận kết quả.')
        intro[-1]=('Kết quả kiểm chứng','Các lượt đo khớp tổng tham chiếu và số luồng yêu cầu. Đầu vào float32, phép nhân và tổng dùng float64.')
        cpu_method=[('Phân chia và ánh xạ','Luồng t trong p luồng nhận đoạn từ ⌊tN/p⌋ đến trước ⌊(t+1)N/p⌋. Các đoạn nối tiếp nhau và chênh nhau tối đa một phần tử. Kiểm tra số luồng bên trong vùng song song.'),
                    ('Gom việc và trao đổi','Mỗi luồng đọc hai mảng trong một lượt, nhân rồi cộng vào tổng riêng. OpenMP gộp các tổng khi kết thúc vùng song song. Không cần mảng tích trung gian.'),
                    ('Trình biên dịch và phạm vi đo',f"{m['compiler']}. Thời gian CPU gồm lời gọi DLL và việc điều phối luồng. Sinh dữ liệu, ghi tệp và biên dịch nằm ngoài thời gian so sánh.")]
        comparison=[]
        for size in ns:
            serial=next(r for r in data if r['n']==size and r['backend']=='serial')
            fastest=min((r for r in data if r['n']==size and 'E' in r),key=ms)
            g=best(size)
            winner=min([('C++ tuần tự',ms(serial)),('OpenMP',ms(fastest)),('GPU',ms(g))],key=lambda x:x[1])
            comparison.append((f"N = {size:,}   /   {winner[0]} có trung vị thấp nhất",
                f"C++ tuần tự {ms(serial):.4f} ms, OpenMP {fastest['p']} luồng {ms(fastest):.4f} ms và GPU {ms(g):.4f} ms. Chỉ so sánh các cấu hình đã đo trên máy này."))
    for slide in [False,True]:
        with PdfPages(out/('Slide_A1_v2.pdf' if slide else 'Bao_cao_A1_v2.pdf')) as pdf:
            textpage(pdf,'Tích vô hướng hai vectơ',intro)
            if complete:
                textpage(pdf,'Thiết kế PCAM trên CPU',cpu_method)
            textpage(pdf,'Thiết kế PCAM trên GPU',methods)
            if not slide:
                textpage(pdf,'Môi trường và kiểm chứng',env)
            for i in range(0,len(result),3):
                textpage(pdf,'Các cấu hình GPU có trung vị thấp nhất',result[i:i+3])
            chart(pdf)
            textpage(pdf,f'Phân tích với N = {n:,}',details)
            if complete:
                scaling(pdf)
                for size in ([] if slide else ns):
                    cp=[r for r in data if r['n']==size and 'E' in r]
                    textpage(pdf,f'OpenMP với N = {size:,}',[
                      ('Cách tính','S(p) = T(1) / T(p) và E(p) = S(p) / p. Dùng thời gian trung vị của cùng phiên bản OpenMP.'),
                      ('Tốc độ và hiệu suất', '   '.join(f"p={r['p']} đạt S={r['S']:.3f}, E={r['E']:.3f}." for r in cp)),
                      ('Đối chiếu với GPU',f"Tỷ số thời gian tuần tự C++ và GPU là {best(size)['S_serial']:.3f}. Tỷ số giữa OpenMP nhanh nhất và GPU là {best(size)['S_best_cpu']:.3f}.")])
                for i in range(0,len(comparison),3):
                    textpage(pdf,'So sánh thời gian từ RAM đến kết quả',comparison[i:i+3])
            if not slide:
                for size in ns:
                    rows=[r for r in data if r['n']==size]
                    fig,ax=plt.subplots(figsize=(13.33,7.5))
                    ax.axis('off')
                    fig.suptitle(f'N = {size:,}    /    Thời gian tổng (ms)',fontsize=20,color=ink)
                    table=ax.table(cellText=[[label(r) if r['L'] else r['backend']+' '+str(r['p'])]+
                        [f"{r['total_ms'][k]:.5f}" for k in ('min','median','max','iqr')] for r in rows],
                        colLabels=['Cấu hình','Min','Trung vị','Max','IQR'],bbox=[0,0,1,1])
                    table.auto_set_font_size(False)
                    table.set_fontsize(10)
                    for (i,j),cell in table.get_celld().items():
                        cell.set_edgecolor('#c2d2df')
                        if not i:
                            cell.set_facecolor(ink)
                            cell.set_text_props(color='white')
                    pdf.savefig(fig)
                    plt.close(fig)
