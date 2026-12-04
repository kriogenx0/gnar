# tiny glTF binary reader/writer helpers for the skater build
import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(path):
    f=open(path,'rb').read();l=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+l]);b=f[20+l+8:]
    def acc(i):
        a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];n=NC[a['type']];dt=np.dtype(CT[a['componentType']])
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);st=bv.get('byteStride',0)
        if st and st!=dt.itemsize*n:
            raw=np.frombuffer(b,np.uint8,count=st*a['count'],offset=off).reshape(a['count'],st)[:,:dt.itemsize*n].copy()
            arr=raw.view(dt)
        else: arr=np.frombuffer(b,dt,count=a['count']*n,offset=off).copy()
        arr=arr.reshape(a['count'],n) if n>1 else arr
        if a.get('normalized'): arr=arr.astype(np.float32)/np.iinfo(dt).max
        return arr
    return j,acc
