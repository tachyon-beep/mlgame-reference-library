#!/bin/bash
# usage: sheets.sh pdf dpi cols rows prefix [first last]
pdf=$1; dpi=$2; cols=$3; rows=$4; pre=$5; f=${6:-1}; l=${7:-999}
tmp=$(mktemp -d)
pdftoppm -f $f -l $l -r $dpi -png "$pdf" $tmp/p
python3 -I - "$pre" $cols $rows $tmp/*.png <<'PY'
import sys
from PIL import Image
pre,cols,rows=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sorted(sys.argv[4:])
n=cols*rows
for k in range(0,len(fs),n):
    ims=[Image.open(f).convert('RGB') for f in fs[k:k+n]]
    w,h=ims[0].size
    s=Image.new('RGB',(cols*w+4*(cols-1),rows*h+4*(rows-1)),(110,110,110))
    for i,im in enumerate(ims): s.paste(im,((i%cols)*(w+4),(i//cols)*(h+4)))
    s.save(f"{pre}-{k//n+1:02d}.png"); print(f"{pre}-{k//n+1:02d}.png",s.size)
PY
rm -rf $tmp
