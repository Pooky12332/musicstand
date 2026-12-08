import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DBName = str(BASE_DIR / "albums.db")

## Basic database Init ##
def init():
	# Hey! Server,
	conn = sqlite3.connect(DBName)
	cur = conn.cursor()

	# Im gonna give you some of my albums, make space.
	# They go likeeee..
	cur.execute('''
		CREATE TABLE IF NOT EXISTS albums (
			id Integer PRIMARY KEY AUTOINCREMENT,
			ean13 Text,
			title Text,
			artist Text,
			coverUrl Text,
			trackCount Integer,
			releaseDate Text,
			playedLast Text,
			playCount Integer DEFAULT 1
		)
	''')

	# Bye bye server!
	conn.commit()
	conn.close()



def saveAlbum(albumData):
	# Hey! Server,
	conn = sqlite3.connect(DBName)
	cur = conn.cursor()

	# Ive got a album for you!
	ean13 = albumData.get('ean13') #     Ye-Mo-Da Hr:Mi:Se
	timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

	# Do you have it already?
	cur.execute('SELECT playCount FROM albums WHERE ean13 = ?', (ean13,))
	row = cur.fetchone()

	if row:
		# Oh you do have it? Lets listen!
		newCount = row[0] + 1
		cur.execute('''
			UPDATE albums
			SET playCount = ?, playedLast = ?
			WHERE ean13 = ?
		''', (newCount, timestamp, ean13))

	else:
		# You dont? Here, take my copy to burn!
		cur.execute('''
			INSERT INTO albums (ean13, title, artist, coverUrl, trackCount, releaseDate, playedLast, playCount)
			VALUES (?, ?, ?, ?, ?, ?, ?, 1)
		''', (
			ean13, 
			albumData.get('title'),
			albumData.get('artist'),
			albumData.get('coverUrl'),
			albumData.get('trackCount'),
			albumData.get('releaseDate'),
			timestamp
		))

	# Bye bye Server!
	conn.commit()
	conn.close()

def getAllAlbums():
	conn = sqlite3.connect(DBName)
	conn.row_factory = sqlite3.Row
	cur = conn.cursor()

	cur.execute('''
		SELECT ean13, title, artist, coverUrl, trackCount, releaseDate, playedLast, playCount
		FROM albums
		ORDER BY artist COLLATE NOCASE ASC, title COLLATE NOCASE ASC
	''')

	rows = cur.fetchall()
	conn.close()
	
	return [dict(row) for row in rows]

def getRecentAlbums(limit=16):
	# Hi server!
	conn = sqlite3.connect(DBName)
	conn.row_factory = sqlite3.Row
	cur = conn.cursor()

	# Can you tell me what your listening to recently?
	cur.execute('''
		SELECT ean13, title, artist, coverUrl, trackCount, releaseDate, playedLast, playCount
		FROM albums
		ORDER BY playedLast DESC
		LIMIT ?
	''', (limit,))

	# Wow thanks server, bye bye
	rows = cur.fetchall()
	conn.close()

	return [dict(row) for row in rows]

def getTopAlbums(limit=16):
	# Hi server!
	conn = sqlite3.connect(DBName)
	conn.row_factory = sqlite3.Row
	cur = conn.cursor()

	# Whats the best of the best, in your opinion
	cur.execute('''
		SELECT ean13, title, artist, coverUrl, trackCount, releaseDate, playedLast, playCount
		FROM albums
		ORDER BY playCount DESC
		LIMIT ?
	''', (limit,))

	# Thanks again sever!
	rows = cur.fetchall()
	conn.close()

	return [dict(row) for row in rows]