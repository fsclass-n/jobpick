import subprocess, re, os, json
from scenes import SCENES
T=os.path.join(os.environ['TEMP'],'vid'); os.chdir(T)
# 1) flicker
r=subprocess.run(['ffmpeg','-v','error','-i','jobpick_final.mp4','-vf','signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=yavg.txt','-f','null','-'],capture_output=True,text=True)
ys=[float(m) for m in re.findall(r'YAVG=([0-9.]+)',open('yavg.txt').read())]
print('frames',len(ys))
spikes=[]
for i in range(1,len(ys)-1):
    a,b=ys[i]-ys[i-1],ys[i+1]-ys[i]
    if abs(a)>4 and abs(b)>4 and a*b<0: spikes.append((i,round(i/30,2),round(ys[i-1],1),round(ys[i],1),round(ys[i+1],1)))
print('single-frame spikes (|d|>4, opposite sign):',len(spikes)); print(spikes[:12])
# per-demo-scene 1s brightness swing (excluding first/last 0.5s)
bad=[]
for sid,s,d,kind,*_ in SCENES:
    if kind!='demo': continue
    seg=ys[int((s+0.5)*30):int((s+d-0.5)*30)]
    sw=max(seg[i:i+30][-1]-min(seg[i:i+30]) if False else (max(seg[i:i+30])-min(seg[i:i+30])) for i in range(0,len(seg)-30,10))
    if sw>6: bad.append((sid,round(sw,1)))
print('demo scenes with >6 brightness swing in 1s:',bad)
# 2) audio per scene
quiet=[]
for sid,s,d,kind,src,label,tag,sents in SCENES:
    if not sents: continue
    r=subprocess.run(['ffmpeg','-v','info','-ss',str(s),'-t',str(d),'-i','jobpick_final.mp4','-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True)
    m=re.search(r'mean_volume: (-?[0-9.]+) dB',r.stderr)
    v=float(m.group(1)); 
    if v<-35: quiet.append((sid,v))
print('scenes quieter than -35dB:',quiet)
r=subprocess.run(['ffmpeg','-v','info','-i','jobpick_final.mp4','-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
print(re.findall(r'I:\s+(-?[0-9.]+) LUFS',r.stderr)[-1:], 'LUFS integrated')
