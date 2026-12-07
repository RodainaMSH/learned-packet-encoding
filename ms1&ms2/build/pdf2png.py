import sys,fitz,os
pdf,out,dpi=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 70
os.makedirs(out,exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out,f))
d=fitz.open(pdf); print('pages',len(d))
for i,p in enumerate(d): p.get_pixmap(dpi=dpi).save(os.path.join(out,f'p{i+1:02d}.png'))
