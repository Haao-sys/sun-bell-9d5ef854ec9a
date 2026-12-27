"""Verify an unzipped movie package. Python 3 stdlib. Does not modify it."""
from pathlib import Path,PurePosixPath
import json,csv,hashlib,re,sys,struct
base=Path(__file__).resolve().parent
def run():
    if not __debug__:raise RuntimeError('Run with normal Python settings.')
    sums=base/'SHA256SUMS.txt'
    names={};size=0
    for line in sums.read_text('utf8').splitlines():
        digest,rel=line.split('  ',1)
        path=base/rel
        assert path.resolve().is_relative_to(base) and path.is_file() and not path.is_symlink()
        assert str(PurePosixPath(rel))==rel and rel not in names and '..' not in PurePosixPath(rel).parts
        assert re.fullmatch('[0-9a-f]{64}',digest)
        with path.open('rb')as f:
            acc=hashlib.sha256()
            for block in iter(lambda:f.read(1<<20),b''):acc.update(block)
        assert digest==acc.hexdigest(),rel
        names[rel]=digest;size+=path.stat().st_size
    print('Verified',len(names),'listed files,',size,'B')
    print('List SHA256',hashlib.sha256(sums.read_bytes()).hexdigest())
    manifest=json.loads((base/'manifest.json').read_text('utf8'))
    payload=manifest['files']
    assert len({e['path']for e in payload})==len(payload)
    assert {e['path']:e['sha256'] for e in payload}=={k:v for k,v in names.items() if k!='manifest.json'}
    assert all(e['bytes']==(base/e['path']).stat().st_size for e in payload)
    proof=json.loads((base/'evidence/frames.json').read_text('utf8'))
    with (base/'shotlist.csv').open(encoding='utf8',newline='')as f:shots=list(csv.DictReader(f))
    want=manifest['shots']
    assert len(proof)==len(shots)==len(want)
    last=0;seen=set()
    for part,fresh,row in zip(shots,proof,want):
        assert part=={k:str(v)for k,v in row.items()}
        first,mid,end=row['first'],row['mid'],row['last']
        assert row['fps']==24 and first==last+1 and (first+end)//2==mid and end-first+1==row['frames']
        assert fresh['shot']==row['shot'] and fresh['mid']==mid and fresh['identical']
        assert fresh['rerender']==fresh['delivered']==names[row['images']%mid]
        assert all(row[k]in names for k in ('contacts','sample','compare'))
        for f in range(first,end+1):
            rel=row['images']%f
            assert names[rel] not in seen
            seen.add(names[rel])
            with (base/rel).open('rb')as fh:q=fh.read(26)
            assert q[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>IIBB',q,16)==(1280,720,16,2)
        last=end
        print(row['shot'],first,mid,end,'OK')
    assert last==len(seen)==manifest['render']['frames']==manifest['render']['seconds']*24
    print('PASS',last,'distinct frames and',len(proof),'saved middle-frame checks')
if __name__=='__main__':run()
