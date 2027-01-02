# reader for the CC0 MakeHuman data (npm ara3d-data)
import gzip,struct,json,numpy as np,os
A='/tmp/claude-0/dl/ara/package/assets/'
TY=dict(Float32Array='<f4',Uint32Array='<u4',Uint16Array='<u2',Int16Array='<i2',Uint8Array='u1')
def pack(f):
    b=gzip.decompress(open(A+f,'rb').read()); assert b[:4]==b'MHP1'; n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n
    return h['meta'],{a['name']:np.frombuffer(b,TY[a['type']],a['length'],o+a['offset']).copy() for a in h['arrays']}
def targets():
    m,a=pack('targets.pack'); out=[]
    for k in 'xyz':
        v=(a[k+'lo'].astype(np.int64)|(a[k+'hi'].astype(np.int64)<<8)); r=np.zeros(len(v),np.int16)
        for t in m['targets'].values(): s,n=t[0],t[1]; r[s:s+n]=(np.cumsum(v[s:s+n])&65535).astype(np.uint16).view(np.int16)
        out.append(r)
    ix=np.zeros(len(a['idx']),np.int64)
    for t in m['targets'].values(): ix[t[0]:t[0]+t[1]]=np.cumsum(a['idx'][t[0]:t[0]+t[1]].astype(np.int64))
    return m['targets'],ix,np.stack(out,1)
CAT=json.load(open(A+'catalog.json'))
