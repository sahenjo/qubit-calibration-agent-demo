from pathlib import Path
import ast, math, sys, json, struct, io, zipfile, hashlib
root=Path(sys.argv[1])
raw=(root/'source.zip').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(raw)==166565 and sha(raw)=='8cdd63da284d00bf777ff5c85fa7288b9e06dcfab3a7b1637d444e5c4f4a0400'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    info=z.getinfo('data/fig2_ramsey_2189.npz')
    assert info.file_size==113565 and info.compress_size<166565
    npz=z.read(info)
allow_pickle=False
def load(a,k,descr,shape,fmt):
    assert not allow_pickle
    expected=math.prod(shape)*struct.calcsize('<'+fmt)
    info=a.getinfo(k+'.npy')
    assert expected<info.file_size<expected+2048
    b=a.read(info); assert b[:8]==b'\x93NUMPY\x01\x00'
    n=struct.unpack_from('<H',b,8)[0];assert 0<n<2048 and len(b)==10+n+expected
    h=ast.literal_eval(b[10:10+n].decode('ascii').strip())
    assert h=={'descr':descr,'fortran_order':False,'shape':shape}
    data=b[10+n:];return data if fmt=='B' else struct.unpack('<'+str(math.prod(shape))+fmt,data)
with zipfile.ZipFile(io.BytesIO(npz)) as a:
    s=load(a,'state_ramsey','|u1',(500,10,75),'B')
    t=load(a,'lab_time_s','<f8',(500,),'d')
    d=load(a,'idle_time_ns','<i4',(75,),'i')
assert min(s)==0 and max(s)==1 and list(d)==list(range(16,2977,40)) and all(math.isfinite(x) for x in t) and all(0<a<b for a,b in zip(t[1:],t[2:])) 
matrix=bytes(sum(s[i*750+j*75+k] for j in range(10)) for i in range(500) for k in range(75))
pooled=[sum(matrix[k::75]) for k in range(75)]
for n,b in [('counts.u8',matrix),('observed.json',json.dumps({'delay_ns':d,'row_times_s':[round(v-t[0],6) for v in t],'pooled_counts':pooled,'counts_shape':[500,75],'shots_per_cell':10},separators=(',',':'),allow_nan=False).encode())]:
    with (root/n).open('xb') as f:f.write(b)
print('matrix',sha(matrix),'time',t[-1]-t[0],'range',min(pooled),max(pooled),'pooled',pooled)
