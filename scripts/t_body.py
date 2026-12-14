import sys; sys.path.insert(0, "/mnt/project-files/partD/scripts/wkm")
import bpy, math
import wk_body as W, wk_scene as S
W.clear()
ob, rig, H = W.build_body("/tmp/wkm/human.json")
cam = S.studio(samples=16, res=(500, 750))
S.shoot(cam, "/tmp/wkm/body_front.png", 0, ortho=2.0, height=0.9, target=(0,0,0.9))
S.shoot(cam, "/tmp/wkm/body_face.png", 25, target=(0,-0.05,1.62), dist=1.2, height=1.65, lens=85)
