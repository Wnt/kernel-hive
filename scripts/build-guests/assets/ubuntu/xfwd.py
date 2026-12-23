#!/usr/bin/python
import socket,select
s=socket.socket()
s.setsockopt(1,2,1)
s.bind(('',6000))
s.listen(5)
p={}
def end(c):
 o=p[c]
 del p[c],p[o]
 c.close()
 o.close()
while 1:
 for c in select.select([s]+p.keys(),[],[])[0]:
  try:
   if c is s:
    a,h=s.accept()
    if h[0]=='10.99.0.1':
     u=socket.socket(socket.AF_UNIX)
     u.connect('/tmp/.X11-unix/X0')
     p[a]=u
     p[u]=a
     a.setsockopt(6,1,1)
     a.setsockopt(1,9,1)
   elif p.has_key(c):
    d=c.recv(65536)
    if d: p[c].sendall(d)
    else: end(c)
  except socket.error:
   if p.has_key(c): end(c)
