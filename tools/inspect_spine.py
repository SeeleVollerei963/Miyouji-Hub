import struct, sys, os, json

def read_varint(data, pos):
    result = 0
    shift = 0
    while True:
        b = data[pos]; pos += 1
        result |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return result, pos

def read_string(data, pos):
    n, pos = read_varint(data, pos)
    if n == 0: return None, pos
    if n == 1: return "", pos
    raw = data[pos:pos+n-1]; pos += n-1
    return raw.decode('utf-8', 'replace'), pos

for path in sys.argv[1:]:
    data = open(path,'rb').read()
    pos = 8
    v, pos = read_string(data,pos)
    x,y,w,hh = struct.unpack_from('>4f', data, pos); pos += 16
    ne = data[pos]; pos += 1
    fps=None
    if ne:
        fps = struct.unpack_from('>f', data, pos)[0]; pos += 4
    ip, pos = read_string(data,pos)
    ap, pos = read_string(data,pos)
    print('='*70)
    print(os.path.basename(path))
    print('version:',v,'size:',round(x,2),round(y,2),round(w,2),round(hh,2),'nonessential:',ne,'fps:',fps)
    print('imagesPath:',ip,'audioPath:',ap,'pos:',pos)
    count, pos = read_varint(data,pos)
    print('string table count:',count)
    vals=[]
    for i in range(count):
        s,pos = read_string(data,pos)
        vals.append(s)
    print('strings:', json.dumps(vals, ensure_ascii=False)[:14000])
