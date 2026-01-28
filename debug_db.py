# debug_db.py
import os

p = r"D:\coding\lost found - flask\instance\lostfound.db"

print("Path:", p)
if os.path.exists(p):
    try:
        os.remove(p)
        print("Deleted successfully!")
    except Exception as e:
        print("Delete failed:", repr(e))
else:
    print("File not found.")