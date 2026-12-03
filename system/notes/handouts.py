import glob,os,re,subprocess,sys
sys.path.insert(0,'/home/claude/notes'); import conv
from build import TITLES
D={1:"lec1",2:"lec",3:"lec3",4:"lec4",5:"lec5"}
out=[]
for u in range(1,6):
    vids=sorted(glob.glob(f"/home/claude/{D[u]}/out/*.mp4")); Ls=sorted(glob.glob(f"/home/claude/{D[u]}/L?.txt"))
    for L,v in zip(Ls,vids):
        num,title,boards=conv.parse(L)
        outs=[it[2] for sg in boards[0]["segs"] for it in sg["items"] if it[0]=="t"]
        keys=[]
        for b in boards[1:-1]:
            for sg in b["segs"]:
                for it in sg["items"]:
                    if it[0]=="b": keys.append((b["title"].replace(" (contd.)",""),it))
        body=[]
        body.append("\\begin{keyidea}[Learning outcomes]\\begin{enumerate}[leftmargin=*,itemsep=0pt]"+"".join("\\item "+conv.fixtext(re.sub(r'^\d+\.\s*','',x)) for x in outs)+"\\end{enumerate}\\end{keyidea}")
        body.append("\\subsection*{Key results}")
        last=None
        for t,it in keys:
            if t!=last: body.append("\\noindent\\textbf{\\sffamily\\color{navy}"+conv.fixtext(t)+"}\\par"); last=t
            body.append(conv.mathitem(it[2]))
        body.append(conv.summary(u,boards[-1]))
        doc=rf"""\documentclass[10pt]{{article}}
\usepackage{{../common/mat3121}}
\renewcommand{{\unitshort}}{{Unit {u} $\cdot$ Lecture {num} handout}}
\begin{{document}}
\begin{{tcolorbox}}[enhanced,colback=navy,colframe=navy,arc=0pt]
{{\color{{white}}\sffamily{{\small MAT 3121 Numerical Analysis II $\cdot$ Unit {u}: {TITLES[u]}}}\\[3pt]{{\Large\bfseries Lecture {num}: {conv.fixtext(title)}}}\\[2pt]{{\small Student handout $\cdot$ companion video: \emph{{{conv.fixtext(os.path.basename(v))}}}}}}}
\end{{tcolorbox}}
{chr(10).join(body)}
\end{{document}}"""
        name=f"MAT3121 U{u} L{num} Handout"
        open(f"handouts/{name}.tex","w").write(doc)
        r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",name+".tex"],cwd="handouts",capture_output=True,text=True)
        r=subprocess.run(["pdflatex","-interaction=nonstopmode","-halt-on-error",name+".tex"],cwd="handouts",capture_output=True,text=True)
        pg=re.findall(r"\((\d+) pages?",r.stdout)
        print(u,num,"OK" if r.returncode==0 else "FAIL",pg, r.stdout[-600:] if r.returncode else "")
