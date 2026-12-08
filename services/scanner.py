import asyncio

import cv2
from pyzbar.pyzbar import decode
from webcam import Webcam

import database as db
from services.album_lookup import albumLookup
from services.connection_manager import manager
from services.display import display


def cameraLoop(loop):
	print("[+] Starting camera loop...")
	webcam = Webcam(src=0, w=1080)
	last_code = None

	# For each frame that comes in
	for frame in webcam:
		rgb = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

		# Check for barcodes
		for result in decode(rgb):
			code = result.data.decode("utf-8")

			# If the code is not the same as the last code we got, then we update the info
			if code != last_code:
				last_code = code
				print(f"[+] Barcode detected: {code}")

				# Look up the data for the given album
				album_data = albumLookup(code)

				if album_data:
					# Send to the database
					db.saveAlbum(album_data)

					# Show it on the LCD
					display.show(album_data["title"], album_data["artist"])

					# Then send data to async event loop to broadcast via WebSocket
					asyncio.run_coroutine_threadsafe(manager.broadcast(album_data), loop)
