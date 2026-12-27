"""Build the silent final cut and the shot proxies from the source PNG sequences.
Python 3.11, numpy and imageio-ffmpeg 0.6.0. No remote fetches or external art.
Usage: python 05_edit/encode.py --out review  [--proxy SH010 | --master | --verify]
Default output is review, beside 01_project. Existing files are checked, never silently replaced.
"""
from pathlib import Path
from collections import Counter
import struct,sys,csv,hashlib,subprocess,os,argparse,zlib
import numpy as np
import imageio_ffmpeg
BASE=Path(__file__).resolve().parents[1]
MOVIE='SunBell'
CUTS=list(csv.DictReader((BASE/'shotlist.csv').open(encoding='utf8')))
FPS=24
CANVAS=(1280,720)
FRAMES=288
def source(row,frame):
    rel=Path(row['images']%frame)
    assert rel.parts==('04_render',row['shot'],'F_%04d.png'%frame)
    return BASE/rel
def frames(selected):
    return [(source(r,f),f)for r in selected for f in range(int(r['first']),int(r['last'])+1)]
def inspect_png(blob):
    b=blob
    assert b[:8]==b'\x89PNG\r\n\x1a\n' and b[-8:-4]==b'IEND'
    assert struct.unpack_from('>IIBB',b,16)==CANVAS+(16,2)
    i=8
    while i<len(b):
        n,c=struct.unpack_from('>I4s',b,i)
        assert c in [b'IHDR',b'sRGB',b'gAMA',b'cHRM',b'pHYs',b'IDAT',b'IEND',b'iCCP']
        assert zlib.crc32(b[i+4:i+n+8])==struct.unpack_from('>I',b,i+n+8)[0]
        i+=n+12
    assert i==len(b)
def scan(clip):
    assert clip[0][1]+len(clip)-1==clip[-1][1]
    seen=set()
    for path,num in clip:
        b=path.read_bytes()
        inspect_png(b)
        h=hashlib.sha256(b).digest()
        assert h not in seen,('duplicate PNG',num)
        seen.add(h)
    return len(seen)
def make(target,clip,proxy):
    if target.exists():
        print('Already encoded, checking existing output.')
        return
    target.parent.mkdir(exist_ok=True,parents=True)
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    args=[ff,'-hide_banner','-nostdin','-loglevel','error','-n','-f','image2pipe','-framerate',str(FPS),'-threads','2','-c:v','png','-i','pipe:0','-map_metadata','-1','-an']
    quality=['-b:v','490k','-maxrate','710k','-bufsize','1000k']if proxy else['-crf','15']
    box=(640,360) if proxy else CANVAS
    args+=['-vf','scale=%d:%d:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p'%box,'-c:v','libx264','-preset','medium','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-frames:v',str(len(clip)),'-movflags','+faststart']+quality+[str(target)]
    with subprocess.Popen(args,stdin=subprocess.PIPE)as writer:
        try:
            for p,i in clip:writer.stdin.write(p.read_bytes())
        finally:writer.stdin.close()
        if writer.wait():raise RuntimeError('H.264 encode failed.')
def probe(target,clip,proxy):
    sequence=imageio_ffmpeg.read_frames(str(target),pix_fmt='rgb24',input_params=['-threads','2'])
    meta=next(sequence);wh=(640,360)if proxy else CANVAS
    assert meta['size']==wh and meta['fps']==FPS and meta['codec']=='h264' and not meta.get('audio_codec')
    assert abs(meta['duration']-len(clip)/FPS)<.025
    d=[];prev=None;count=0
    for data in sequence:
        frame=np.frombuffer(data,dtype=np.uint8).reshape(wh[1],wh[0],3)[::4,::4,:].astype('float32')
        if prev is not None:d.append(float(np.abs(frame-prev).mean()))
        count+=1;prev=frame
    assert count==len(clip) and max(d)>.22 and np.mean(d)>.064
    slug='proxy' if proxy else 'master'
    print('%s %s %d-%d | %dx%d | %d frames | 24 fps | %.6fs | adjacent samples mean %.4f, max %.4f | %d B | SHA256 %s'%(slug,target.name,clip[0][1],clip[-1][1],wh[0],wh[1],count,count/FPS,np.mean(d),max(d),target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest()),flush=True)
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'review')
    cli.add_argument('--proxy',nargs='+')
    cli.add_argument('--master',action='store_true')
    cli.add_argument('--verify',action='store_true')
    args=cli.parse_args()
    assert __debug__ and [i for p,i in frames(CUTS)]==list(range(1,FRAMES+1))
    assert not args.proxy or set(args.proxy).issubset({x['shot']for x in CUTS})
    print('Encoder FFmpeg',imageio_ffmpeg.get_ffmpeg_version(),'via imageio-ffmpeg',imageio_ffmpeg.__version__, 'H.264 / bt709 / yuv420p / no audio')
    selected=[r for r in CUTS if not args.proxy or r['shot'] in args.proxy]
    if not args.master:
        for row in selected:
            clip=frames([row]);target=args.out/'08_preview'/row['shot']/'small.mp4'
            if args.proxy:scan(clip)
            if not args.verify:make(target,clip,True)
            probe(target,clip,True)
    if not args.proxy:
        clip=frames(CUTS)
        print('Unique PNG 16-bit images:',scan(clip))
        target=args.out/'07_output'/(MOVIE+'.mp4')
        if not args.verify:make(target,clip,False)
        probe(target,clip,False)
    print('PASS')
if __name__=='__main__':main()
