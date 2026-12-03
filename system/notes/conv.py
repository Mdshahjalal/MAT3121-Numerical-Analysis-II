import re, os, sys
from PIL import Image
DIRS={1:"lec1",2:"lec",3:"lec3",4:"lec4",5:"lec5"}
NUMW=set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand point half halves third thirds quarter quarters fifth fifths sixth eighth ninths tenth tenths".split())
MATHW=set("squared cubed plus minus equals equal divided times over root inverse transpose sub superscript prime dash".split())
SKIP=re.compile(r"(?i)assalamu|allah hafez|pause and think|very good|my dear students|welcome back|welcome to|this is lecture|thank you|good health|for homework|next time|a question for you|^yes\b|^no\b")
DROPSTART=("And so on","Here is","Here are","Look at","Watch","Take ","Now the","Let me","Let us","Only ","Then ","First,","Second,","Third,","Iteration","Row ","Step ","Check","Compare","For example","Example","Our ","Again","Remember")
DROPIN=("board","picture","the curve","the plot","you see","calculator","press ","the table","this table","the graph","shown","on the left","on the right")
def keep_sentence(s):
    w=re.findall(r"[A-Za-z']+",s)
    if not w or SKIP.search(s): return False
    if len(w)<7 or s.rstrip().endswith("?") or s.startswith(DROPSTART) or any(d in s.lower() for d in DROPIN): return False
    lw=[x.lower() for x in w]
    if any(x in NUMW for x in lw) or any(x in MATHW for x in lw): return False
    singles=[x for i,x in enumerate(w) if len(x)==1 and not (x in "aAI")]
    if len(singles)>=1: return False
    if re.search(r"\b[A-Z][a-z]? [a-z]\b",s): return False
    return True
def prose(text):
    text=text.replace(" ... "," ")
    sents=re.split(r"(?<=[.!?])\s+",text)
    k=[s for s in sents if keep_sentence(s)]
    return " ".join(k)
UNI={"✓":r"\checkmark{}","•":"", "≈":r"$\approx$","→":r"$\to$","×":r"$\times$","≤":r"$\leq$","≥":r"$\geq$","°":r"\textdegree{}","−":"-","…":r"\ldots{}","—":"---","–":"--","λ":r"$\lambda$","π":r"$\pi$","ω":r"$\omega$","α":r"$\alpha$","Δ":r"$\Delta$","∞":r"$\infty$","ρ":r"$\rho$","½":r"$\frac12$"}
def fixtext(s):
    # outside math only
    parts=re.split(r"(\$[^$]*\$)",s); out=[]
    for p in parts:
        if p.startswith("$") and p.endswith("$") and len(p)>1: out.append(p)
        else:
            for a,b in UNI.items(): p=p.replace(a,b)
            p=p.replace("&",r"\&").replace("%",r"\%").replace("#",r"\#")
            out.append(p)
    return "".join(out)
COL={"y":"accent","p":"warnc","g":"solc","c":"defc","w":"black"}
def mathitem(body):
    b=body.strip()
    if b.startswith("$") and b.endswith("$") and b.count("$")==2: return "\\begin{center}\\adjustbox{max width=\\linewidth}{$\\displaystyle "+b[1:-1]+"$}\\end{center}"
    return "\\begin{center}\\adjustbox{max width=\\linewidth}{"+b+"}\\end{center}"
def figure(unit,name):
    src=f"/home/claude/{DIRS[unit]}/cache/plot_{name}.png"
    dst=f"/home/claude/notes/fig/u{unit}_{name}.png"
    if not os.path.exists(dst):
        im=Image.open(src).convert("RGBA"); bg=Image.new("RGBA",im.size,(30,58,44,255)); bg.alpha_composite(im); bg.convert("RGB").save(dst)
    return f"\\begin{{center}}\\includegraphics[width=0.82\\linewidth]{{../fig/u{unit}_{name}.png}}\\end{{center}}"
def parse(path):
    lines=open(path,encoding="utf8").read().splitlines()
    num,title=[s.strip() for s in lines[0][1:].split("|")]
    boards=[];cur=None
    for ln in lines[1:]:
        if not ln.strip(): continue
        if ln.startswith("="): cur={"title":ln[1:].strip(),"segs":[]}; boards.append(cur)
        elif ln.startswith(">"): cur["segs"].append({"text":ln[1:].strip(),"items":[]})
        else:
            tag,_,body=ln.partition(" "); kind,_,color=tag.partition(".")
            cur["segs"][-1]["items"].append((kind,color or "w",body.strip()))
    return int(num),title,boards
def lecture(unit,L,video):
    num,title,boards=parse(f"/home/claude/{DIRS[unit]}/{L}.txt")
    o=[f"\\section{{Lecture {num}: {fixtext(title)}}}\\label{{lec:{num}}}",
       f"\\noindent{{\\small\\sffamily\\color{{navy}}Video: \\emph{{{fixtext(video)}}}}}\\par\\medskip"]
    # outcomes + overview from title board
    tb=boards[0]; outs=[it[2] for sg in tb["segs"] for it in sg["items"] if it[0]=="t"]
    ov=prose(" ".join(sg["text"] for sg in tb["segs"]))
    if ov: o.append(ov+"\n")
    if outs:
        o.append("\\begin{keyidea}[Learning outcomes]\n\\begin{enumerate}[leftmargin=*,itemsep=1pt]")
        o+= ["\\item "+fixtext(re.sub(r"^\d+\.\s*","",x)) for x in outs]
        o.append("\\end{enumerate}\n\\end{keyidea}")
    last=len(boards)-1
    for bi,b in enumerate(boards[1:],1):
        t=b["title"]
        if bi==last:
            o.append(summary(unit,b)); continue
        o.append(f"\\subsection{{{fixtext(t)}}}")
        for sg in b["segs"]:
            p=prose(sg["text"])
            if p: o.append(fixtext(p)+"\n")
            o+= [item(unit,it) for it in sg["items"]]
    return "\n".join(o)
def item(unit,it):
    k,c,body=it
    if k=="m": return mathitem(body) if c=="w" else "{\\color{%s}%s}"%(COL.get(c,"black"),mathitem(body))
    if k=="b": return "\\begin{resbox}\n"+mathitem(body)+"\n\\end{resbox}"
    if k=="p": return figure(unit,body)
    if k in "tT":
        s=fixtext(body)
        if body.startswith("•"): s="\\textbullet\\ "+fixtext(body[1:].strip())
        if c=="p": return "\\begin{pitfall}[Note]\n"+s+"\n\\end{pitfall}"
        if c in ("g","c","y"): return "\\noindent{\\color{%s}\\sffamily %s}\\par\\smallskip"%(COL[c],s)
        return "\\noindent "+s+"\\par\\smallskip"
    if k in "hH": return "\\paragraph{"+fixtext(body)+"}"
    return ""
def summary(unit,b):
    qa=[];summ=[];hw=[];rest=[]
    for sg in b["segs"]:
        for it in sg["items"]:
            k,c,body=it
            if k=="t" and body.startswith(("Q:","Q ")): qa.append(("Q",body[2:].strip()))
            elif k=="t" and body.startswith(("A:","A ")): qa.append(("A",body[2:].strip()))
            elif k=="t" and body.startswith("•"): summ.append(body[1:].strip())
            elif k=="t" and c=="y" and body.startswith("Next"): pass
            else: hw.append(it)
    o=[]
    if qa:
        o.append("\\begin{keyidea}[Quick check]")
        for t,s in qa: o.append(("\\textbf{Q.} " if t=="Q" else "\\textbf{A.} ")+fixtext(s)+"\\par")
        o.append("\\end{keyidea}")
    if summ:
        o.append("\\begin{summarybox}[Summary]\n\\begin{itemize}[leftmargin=*,itemsep=1pt]")
        o+=["\\item "+fixtext(s) for s in summ]; o.append("\\end{itemize}\n\\end{summarybox}")
    if hw:
        o.append("\\begin{problem}{Homework (from the video)}")
        o+=[item(unit,it) for it in hw]; o.append("\\end{problem}")
    return "\n".join(o)
if __name__=="__main__":
    print(lecture(int(sys.argv[1]),sys.argv[2],sys.argv[3]))
