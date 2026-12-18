"""Build the self-contained Minecraft edition, including 9 editor files and 3 rigged GLBs."""
from exchange import *
import pack,scope,viewer
from export import encode
import base64,json
def main():
    out=ROOT/'dist'/'Minecraft'
    pack.RES=DATA
    maps=DATA/'textures/entity'
    scope.TEX=maps
    states=[]
    for k in KINDS:
        m=build(k)
        m.save_pix()
        pack.write(m)
        for mode in ['rest','glide','bones']:write_project(m,mode)
        textures(k)
        encode(k,m,out/'GLB',maps/f'{k}.png',True)
        v=viewer.blocks(m,maps)
        v['painted']=[base64.b64encode((maps/f"{k}_{i}.png").read_bytes()).decode('ascii') for i in (1,2,3)]
        states.append(v)
    content=viewer.HT.read_text(encoding="utf-8-sig").replace("/*MESH*/",json.dumps(states,separators=(",",":")))
    content=content.replace("三相飞龙 · 模型展厅","三相飞龙 · 方块版模型展厅").replace("TRIUNE WYVERNS","MINECRAFT EDITION")
    (out/"TriuneWyverns-MC-3D.html").write_text(content,encoding="utf-8")
    print("Block edition files ready")
if __name__=="__main__":main()
