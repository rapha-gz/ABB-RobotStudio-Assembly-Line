"""Puts the delivery folder in one zip (the limit of the course is 200 MB)
python make_zip.py ../delivery ../EmberyLine_Pack_Delivery.zip"""
import os
import sys
import zipfile

folder, target = sys.argv[1:3]
STORED = ('.mp4', '.rspag', '.jpg', '.png')      # already compressed

with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
    for path, _, names in os.walk(folder):
        for name in sorted(names):
            if not name.startswith('~$'):
                f = os.path.join(path, name)
                z.write(f, os.path.relpath(f, folder), zipfile.ZIP_STORED if name.endswith(STORED) else None)

with zipfile.ZipFile(target) as z:
    for i in z.infolist():
        print('%8.1f MB  %s' % (i.file_size / 1e6, i.filename))
    print('damaged files:', z.testzip())
print('%.1f MB' % (os.path.getsize(target) / 1e6))
