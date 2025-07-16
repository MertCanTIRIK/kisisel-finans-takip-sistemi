import sqlite3

db = sqlite3.connect("butce_takip.db")
cursor = db.cursor()

print("KULLANICILAR:")
for row in cursor.execute("SELECT * FROM kullanicilar"):
    print(row)

print("\nKATEGORİLER:")
for row in cursor.execute("SELECT * FROM kategoriler"):
    print(row)

db.close()