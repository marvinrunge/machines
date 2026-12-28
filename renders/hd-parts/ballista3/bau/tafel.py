import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out, cols, fs = a[0], int(a[1]), a[2:]; ims = []
for f in fs:
    i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(h, w, 4)
    if (w, h) != (fs and ims and ims[0].shape[1::-1] or (w, h)): pass
    ims.append(q)
H = max(q.shape[0] for q in ims); Wd = max(q.shape[1] for q in ims)
pad = [np.pad(q, ((H - q.shape[0], 0), (0, Wd - q.shape[1]), (0, 0)), constant_values=1) for q in ims]
while len(pad) % cols: pad.append(np.ones_like(pad[0]))
rows = [np.concatenate(pad[i:i + cols], 1) for i in range(0, len(pad), cols)][::-1]
s = np.concatenate(rows, 0); j = bpy.data.images.new("s", s.shape[1], s.shape[0]); j.pixels.foreach_set(s.ravel()); j.filepath_raw = out; j.file_format = "PNG"; j.save()
