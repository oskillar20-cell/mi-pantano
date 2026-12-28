import sys,time,numpy as np; sys.path.insert(0,'/home/user/alta/lib')
import mdt
e0,n0,e1,n1=289000,4283000,331000,4325000
t=time.time()
a=mdt.baja('Elevacion25830_5',e0,n0,e1,n1,res=5,lado=7000,hilos=4)
print(a.shape,round(time.time()-t),'s',np.isnan(a).mean())
np.save('/home/user/alta/dat/la-serena/c1_5.npy',a)
