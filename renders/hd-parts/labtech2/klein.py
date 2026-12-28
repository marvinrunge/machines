import bpy,sys
for f in sys.argv[sys.argv.index("--")+1:]:
    a,b=f.split("="); i=bpy.data.images.load(a); i.scale(2048,2048); i.filepath_raw=b; i.file_format="PNG"; i.save()
