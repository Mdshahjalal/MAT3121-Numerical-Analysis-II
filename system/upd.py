import uno, sys, os, time, subprocess
from com.sun.star.beans import PropertyValue
def pv(n,v): p=PropertyValue(); p.Name=n; p.Value=v; return p
proc=subprocess.Popen(["soffice","--headless","--invisible","--norestore",'--accept=socket,host=localhost,port=2002;urp;'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
ctx=uno.getComponentContext(); r=ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver",ctx)
for i in range(60):
    try: c=r.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
desk=c.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop",c)
for f in sys.argv[1:]:
    u=uno.systemPathToFileUrl(os.path.abspath(f))
    d=desk.loadComponentFromURL(u,"_blank",0,(pv("Hidden",True),))
    d.refresh() if hasattr(d,'refresh') else None
    ix=d.getDocumentIndexes()
    for i in range(ix.getCount()): ix.getByIndex(i).update()
    d.storeToURL(u,(pv("FilterName","MS Word 2007 XML"),))
    d.storeToURL(u[:-5]+".pdf",(pv("FilterName","writer_pdf_Export"),pv("FilterData",uno.Any("[]com.sun.star.beans.PropertyValue",tuple([pv("ExportBookmarks",True),pv("UseTaggedPDF",True)])))))
    d.close(True); print("ok",f)
desk.terminate(); proc.wait(timeout=30)
