import zlib, struct, os
base=os.path.expanduser("~/workspace/david-apk-build/res")
sizes={"mipmap-mdpi":48,"mipmap-hdpi":72,"mipmap-xhdpi":96,"mipmap-xxhdpi":144,"mipmap-xxxhdpi":192}
def chunk(t,data):
    c=struct.pack(">I",len(data))+t+data
    return c+struct.pack(">I",zlib.crc32(t+data)&0xffffffff)
def png(size):
    rows=[]
    for y in range(size):
        row=bytearray([0])
        for x in range(size):
            u,v=x/size,y/size
            # rounded-corner background gradient blue
            r=0.20
            cx=min(max(u,r),1-r); cy=min(max(v,r),1-r)
            if (u-cx)**2+(v-cy)**2>r*r:
                px=(0,0,0,0)
            else:
                t=(u+v)/2
                px=(int(37+(30-37)*t),int(99+(64-99)*t),int(235+(175-235)*t),255)
                # white calendar page
                if 0.20<=u<=0.80 and 0.24<=v<=0.82:
                    px=(255,255,255,255)
                    if v<=0.40: px=(220,38,38,255)  # red header
                    else:
                        # grid dots
                        gu=(u-0.27)/0.115; gv=(v-0.48)/0.115
                        if 0<=gu<4 and 0<=gv<3:
                            du=gu-int(gu)-0.5; dv=gv-int(gv)-0.5
                            if du*du+dv*dv<0.09: px=(37,99,235,255)
                # rings
                for rx in (0.33,0.67):
                    if abs(u-rx)<0.035 and 0.16<=v<=0.32: px=(226,232,240,255)
            row+=bytes(px)
        rows.append(bytes(row))
    raw=b"".join(rows)
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,6,0,0,0))
            +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
for d,s in sizes.items():
    os.makedirs(os.path.join(base,d),exist_ok=True)
    p=os.path.join(base,d,"ic_launcher.png")
    open(p,"wb").write(png(s))
    print(p,s,os.path.getsize(p))
