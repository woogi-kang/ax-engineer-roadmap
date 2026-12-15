from PIL import Image, ImageDraw, ImageFont
import os
F="/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
def cup(name, fill, top, out):
    im=Image.new("RGB",(640,480),(246,241,232)); d=ImageDraw.Draw(im)
    d.ellipse((170,330,470,400),fill=(220,210,195))
    d.polygon([(200,150),(440,150),(410,360),(230,360)],fill=(255,255,255),outline=(60,60,60),width=4)
    d.ellipse((200,130,440,175),fill=top,outline=(60,60,60),width=4)
    d.arc((410,190,490,290),-90,90,fill=(60,60,60),width=10)
    f=ImageFont.truetype(F,46); d.text((320,430),name,font=f,fill=(40,40,40),anchor="mm")
    im.save(out,optimize=True)
cup("아메리카노",(80,50,30),(60,35,20),"1.png")
cup("라떼",(200,160,120),(225,195,160),"2.png")
cup("모카",(110,70,45),(140,90,60),"3.png")
cup("녹차",(120,170,90),(150,195,110),"4.png")
# receipt
im=Image.new("RGB",(360,520),(255,255,255)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,26)
y=30
for line in ["넥스트 카페 영수증","------------------","아메리카노 x2   9,000","라떼 x1         5,000","------------------","합계           14,000"]:
    d.text((30,y),line,font=f,fill=(30,30,30)); y+=50
im.save("receipt.png",optimize=True)
# big file 60MB (random bytes so it does not compress)
with open("big.bin","wb") as fh: fh.write(os.urandom(60*1024*1024))
