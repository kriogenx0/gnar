# Embeds models/skater.glb into index.html (the page carries the skater inline so it also works as a single-file artifact)
#   python3 tools/embed_skater.py
import base64,re,os
root=os.path.join(os.path.dirname(__file__),'..')
s=open(os.path.join(root,'index.html')).read()
b=base64.b64encode(open(os.path.join(root,'models/skater.glb'),'rb').read()).decode()
s,n=re.subn(r'(<script type="application/octet-stream" id="skater-glb">)[^<]*(</script>)',lambda m:m.group(1)+b+m.group(2),s)
assert n==1
open(os.path.join(root,'index.html'),'w').write(s);print('embedded',len(b)//1024,'KB')
