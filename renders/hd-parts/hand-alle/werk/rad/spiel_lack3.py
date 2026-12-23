"""One-off: two games started at once may keep the same texture; the second's copy is not needed."""
f = "C:/Projekte/machines/game/scripts/ClassicAssets.cs"; raw = open(f, "rb").read(); nl = b"\r\n" if b"\r\n" in raw else b"\n"
def one(a, b):
    global raw; a, b = (q.replace("\n", nl.decode()).encode() for q in (a, b)); assert raw.count(a) == 1, a; raw = raw.replace(a, b)
one('''            var writing = $"{kept}.{System.Environment.CurrentManagedThreadId}";
            File.WriteAllBytes(writing, dds);
            File.Move(writing, kept, overwrite: true);
''', '''            var writing = $"{kept}.{System.Environment.ProcessId}-{System.Environment.CurrentManagedThreadId}";
            try
            {
                File.WriteAllBytes(writing, dds);
                File.Move(writing, kept, overwrite: true);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                // Another game started beside this one keeps the same picture just now: its copy will do.
                try { File.Delete(writing); }
                catch (Exception again) when (again is IOException or UnauthorizedAccessException) { }
            }
''')
open(f, "wb").write(raw)
