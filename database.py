import sqlite3
from datetime import datetime

DBName = "albums.db"

def initDB():
	conn = sqlite3.connect(DBName)
	cur = conn.cursor()

	cur.execute('''
		CREATE TABLE IF NOT EXISTS albums (
			id INTEGER PRIMARY KEY AUTOINCREMENT
		)
	''')