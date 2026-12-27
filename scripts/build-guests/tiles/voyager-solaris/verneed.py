"""verneed.py IN OUT LIB VERSION: mark one needed version of a big-endian ELF32 as weak, so that ld.so.1 of an older Solaris only skips it."""
import struct,sys
b=bytearray(open(sys.argv[1],'rb').read()); lib,ver=sys.argv[3].encode(),sys.argv[4].encode()
sh,=struct.unpack_from('>I',b,32); es,n=struct.unpack_from('>HH',b,46)
S=[struct.unpack_from('>10I',b,sh+i*es) for i in range(n)]
st=lambda o,x:bytes(b[o+x:b.index(0,o+x)])
hit=0
for s in S:
    if s[1]!=0x6ffffffe: continue
    o=s[4]; so=S[s[6]][4]
    while 1:
        _,cnt,f,aux,nx=struct.unpack_from('>HHIII',b,o); a=o+aux
        for _ in range(cnt):
            h,fl,ot,nm,an=struct.unpack_from('>IHHII',b,a); print(st(so,f).decode(),st(so,nm).decode(),fl)
            if st(so,f)==lib and st(so,nm)==ver: struct.pack_into('>H',b,a+4,fl|2); hit+=1
            a+=an
        if not nx: break
        o+=nx
open(sys.argv[2],'wb').write(b); print('patched',hit)
