# How art/pod, cryo_pods, tree and coolant_loop were lifted from the 2016 files. Needs those PSDs; edit U to point at them.
import numpy as np,cv2
from PIL import Image
from psd_tools import PSDImage
Image.MAX_IMAGE_PIXELS=None
U='/mnt/user-data/uploads/'; O='art/'
ship=Image.open(O+'4k_ship.jpg').convert('RGB')
def km(im,n):
    a=np.array(im.convert('RGB')); L=cv2.cvtColor(a,cv2.COLOR_RGB2LAB).reshape(-1,3).astype(np.float32); L[:,1:]*=1.8
    cv2.setRNGSeed(1); _,l,c=cv2.kmeans(L[::1],n,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS); c[:,1:]/=1.8
    pal=cv2.cvtColor(c.clip(0,255).astype(np.uint8)[None],cv2.COLOR_LAB2RGB)[0]; return Image.fromarray(pal[l.ravel()].reshape(a.shape))
def quant(im,n):
    im=im.convert('RGBA'); a=np.array(im)[...,3]; q=km(im,n)
    return Image.fromarray(np.dstack([np.array(q),np.where(a>110,255,0).astype(np.uint8)]))
# pod
quant(ship.crop((4703,761,4989,976)).resize((424,320),Image.LANCZOS),40).save(O+'pod.png')
# cryo pods from room 102
c=ship.crop((6458,1286,6534,1364)); g=np.array(c.convert('L')); m=(g<236).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))); ff=np.pad(m,1); mask=np.zeros((ff.shape[0]+2,ff.shape[1]+2),np.uint8); f=ff.copy(); cv2.floodFill(f,mask,(0,0),2); solid=(f!=2)[1:-1,1:-1]
rgba=Image.fromarray(np.dstack([np.array(c),(solid*255).astype(np.uint8)])); quant(rgba.resize((114,117),Image.LANCZOS),28).save(O+'cryo_pods.png')
# tree
p=PSDImage.open(U+'c84a1a1d-tree_room.psd'); cv=Image.new('RGBA',p.size,(0,0,0,0))
for l in p:
    if l.name in('Layer 7','Layer 6','Layer 3','Layer 4','Layer 5'):
        i=l.topil().convert('RGBA'); a=np.array(i).astype(float); a[...,3]*=l.opacity/255; t=Image.new('RGBA',p.size,(0,0,0,0)); t.paste(Image.fromarray(a.astype(np.uint8)),l.bbox[:2]); cv.alpha_composite(t)
cv.paste((0,0,0,0),(0,0,4000,1060)); cv.paste((0,0,0,0),(0,0,1600,3000)); b=cv.getchannel('A').point(lambda v:255 if v>110 else 0).getbbox(); print('tree',b); t=cv.crop(b); h=400
quant(t.resize((int(t.width*h/t.height),h),Image.LANCZOS),28).save(O+'tree.png')
# coolant loop
p=PSDImage.open(U+'Game build Pixel/engine.psd'); cv=Image.new('RGBA',p.size,(0,0,0,0))
for l in p:
    if l.name in('Pipes blue','blue pipe knuckles'):
        t=Image.new('RGBA',p.size,(0,0,0,0)); i=l.topil().convert('RGBA'); t.paste(i,l.bbox[:2]); cv.alpha_composite(t)
k=.0968; b=cv.getbbox(); t=cv.crop(b); a=(np.array(t)[...,3]>90).astype(np.uint8); a=cv2.morphologyEx(np.pad(a,20),cv2.MORPH_CLOSE,np.ones((25,25))); a[20+40:20+90,1950:-20]|=0
ff=a.copy(); a[45,2060:3100]=1; ff=a.copy(); cv2.floodFill(ff,np.zeros((a.shape[0]+2,a.shape[1]+2),np.uint8),(0,0),2); ins=(ff!=2)[20:-20,20:-20]; bg=Image.fromarray(np.dstack([np.full(ins.shape,v,np.uint8) for v in(150,176,208)]+[(ins*255).astype(np.uint8)])); bg.alpha_composite(t); t=bg; quant(t.resize((int(t.width*k),int(t.height*k)),Image.LANCZOS),20).save(O+'coolant_loop.png')
