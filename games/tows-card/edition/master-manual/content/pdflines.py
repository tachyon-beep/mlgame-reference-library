"""Lines of a PDF page in content-stream order, character by character (PyMuPDF get_texttrace).
usage: python content/pdflines.py 12 13   prints those pages line by line with position, size and font."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import html, re
import pymupdf
SRC=paths.rules_pdf()
F={'DejaVuSerif':'r','DejaVuSerif-Bold':'B','DejaVuSerif-Italic':'i','DejaVuSans':'s','DejaVuSans-Bold':'SB','DejaVuSansMono-Bold':'M','LatinModernMath-Regular':'m','DejaVuSerif-BoldItalic':'Bi'}
_doc=None
def doc(path=SRC):
    global _doc
    if _doc is None or _doc.name!=path: _doc=pymupdf.open(path)
    return _doc
def lines(pn, path=SRC):
    """Lines of page pn in content-stream order. Each: x0,x1,y,sz,col,f (first font), runs [(font,text)], text."""
    pg=doc(path)[pn-1]; out=[]; cur=None
    for sp in pg.get_texttrace():
        f=F.get(sp['font'],sp['font']); sz=round(sp['size'],1); col=sp['color']
        col=tuple(round(c,2) for c in col) if isinstance(col,(tuple,list)) else col
        for c in sp['chars']:
            ch=chr(c[0]); ox,oy=c[2]; bx0,by0,bx1,by1=c[3]
            if ch in '  ':
                if cur is not None and cur['runs'] and not cur['runs'][-1][1].endswith(' '): cur['runs'].append([cur['runs'][-1][0],' '])
                continue
            if cur is not None and c[1]==-1:
                cur['runs'][-1][1]+=ch; continue   # second half of a ligature glyph
            new = cur is None or abs(oy-cur['y'])>0.7 or ox<cur['x1']-3 or ox-cur['x1']>sz*1.0
            if new:
                cur={'x0':ox,'x1':bx1,'y':oy,'sz':sz,'col':col,'f':f,'runs':[[f,ch]],'seq':sp['seqno'],'lb':(bx0,by0,bx1,by1)}
                out.append(cur)
            else:
                gap=ox-cur['x1']
                if gap>sz*0.17 and not cur['runs'][-1][1].endswith(' '): cur['runs'].append([cur['runs'][-1][0],' '])
                if cur['runs'][-1][0]==f: cur['runs'][-1][1]+=ch
                else: cur['runs'].append([f,ch])
                cur['x1']=bx1; cur['lb']=(bx0,by0,bx1,by1)
    for l in out:
        # merge a trailing/leading space into runs properly
        l['text']=''.join(r[1] for r in l['runs']).strip()
    return [l for l in out if l['text']]
def esc(t): return html.escape(t, quote=False)
def runs_html(runs):
    out = ''
    for f, t in runs:
        t = esc(t)
        if not t: continue
        if f in ('B',) and t.strip(): out += '<strong>' + t + '</strong>'
        elif f in ('i',) and t.strip(): out += '<em>' + t + '</em>'
        elif f == 'Bi' and t.strip(): out += '<strong><em>' + t + '</em></strong>'
        else: out += t
    out = out.replace('</strong><strong>', '').replace('</em><em>', '')
    out = re.sub(r'</strong>(\s+)<strong>', r'\1', out); out = re.sub(r'</em>(\s+)<em>', r'\1', out)
    return out.strip()

if __name__=='__main__':
    for pn in [int(a) for a in sys.argv[1:]]:
        print('=== page',pn)
        for l in lines(pn):
            fs=''.join(dict.fromkeys(r[0] for r in l['runs'] if r[1].strip()))
            print(f"{l['x0']:5.0f} {l['y']:5.0f} {l['x1']:5.0f} {l['sz']:<4} {fs:5} {str(l['col'])[:14]:14} | {l['text'][:110]}")
