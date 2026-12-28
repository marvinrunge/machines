D="C:/Projekte/machines/renders/hd-parts/hand-sarge/"
def ed(f,a,b):
    s=open(D+f,encoding="utf8").read(); print(s.count(a)); open(D+f,"w",encoding="utf8").write(s.replace(a,b))
ed("eisenv/modell.py",' part(k, J[2], C[0], 1, .54, .99',' field(k, face(J[2], C[0], 1)[0], -.60, .0, .34, .15, 4, .060); part(k, J[2], C[0], 1, .54, .99')
ed("eisen/modell.py","-.02, .0, .36, .16, 4, .090, box","SIGN.08, -.02, .36, .16, 4, .090, box".replace("SIGN",""))
