"""Render SunBell in the saved 16-bit settings. Offline. Blender 4.5.18 / bpy."""
import bpy
from pathlib import Path
import argparse,struct,sys,zlib,tempfile,hashlib,time
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'01_project'/'SunBell.blend'
def plain_png(b):
    assert b[:8]==b'\x89PNG\r\n\x1a\n'
    pos=8
    data=bytearray(b[:8])
    kinds=[]
    while pos<len(b):
        size,ty=struct.unpack_from('>I4s',b,pos)
        end=pos+12+size
        assert end<=len(b)
        assert zlib.crc32(b[pos+4:end-4])==struct.unpack_from('>I',b,end-4)[0]
        if ty==b'IHDR':assert struct.unpack_from('>IIBB',b,pos+8)==(1280,720,16,2)
        # Remove variable host and time metadata. Preserve colour samples byte for byte.
        if ty in (b'IHDR',b'IDAT',b'IEND',b'pHYs',b'sRGB',b'gAMA',b'cHRM',b'iCCP',b'PLTE'):
            data.extend(b[pos:end]);kinds.append(ty)
        pos=end
    assert kinds[0]==b'IHDR' and kinds[-1]==b'IEND' and b'IDAT'in kinds
    return bytes(data)
def digest(blob):return hashlib.sha256(blob).hexdigest()
def main():
    cli=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else sys.argv[1:]
    parser=argparse.ArgumentParser()
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int,default=288)
    parser.add_argument('--out',type=Path,default=ROOT/'recheck')
    parser.add_argument('--source',type=Path,default=SOURCE)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args(cli)
    assert __debug__ and 1<=args.first<=args.last<=288
    master=digest(args.source.read_bytes())
    bpy.ops.wm.open_mainfile(filepath=str(args.source.resolve()),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert sc.render.resolution_x==1280 and sc.render.resolution_y==720
    assert sc.render.image_settings.color_depth=='16' and sc.render.fps==24
    assert sc.frame_start==1 and sc.frame_end==288
    print('SOURCE',master,'bpy',bpy.app.version_string,'range',args.first,args.last,flush=True)
    t=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='SunBell_') as tmp:
        tmpfile=Path(tmp)/'frame.png'
        for f in range(args.first,args.last+1):
            sc.frame_set(f)
            assert sc.camera is not None
            name=sc.camera.name.split(' | ')[0]
            assert name in ['SH%03d'%(10*j) for j in range(1,7)]
            path=args.out/name/('F_%04d.png'%f)
            if path.is_file():
                if not args.resume:raise FileExistsError(str(path))
                prior=path.read_bytes()
                assert prior==plain_png(prior)
                print('SKIP',f,digest(prior),flush=True)
                continue
            t0=time.monotonic()
            sc.render.filepath=str(tmpfile)
            assert 'FINISHED' in bpy.ops.render.render(write_still=True)
            frame=plain_png(tmpfile.read_bytes())
            path.parent.mkdir(exist_ok=True,parents=True)
            with path.open('xb')as fh:fh.write(frame)
            print('FRAME',f,name,len(frame),digest(frame),'t %.3f'%(time.monotonic()-t0),flush=True)
    assert master==digest(args.source.read_bytes())
    print('DONE',args.first,args.last,'seconds %.3f'%(time.monotonic()-t),flush=True)
if __name__=='__main__':main()
