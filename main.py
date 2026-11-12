from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from webcam import Webcam
from pyzbar.pyzbar import decode
import threading
import requests
import asyncio
import cv2

## Local Imports ##
import database as db

## FastAPI App ##
app = FastAPI()

# We need this allow the websocket between the camera and the frontend to talk to eachother
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"]
)

# Mount all our files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/scripts", StaticFiles(directory="scripts"), name="scripts")
templates = Jinja2Templates(directory="templates")



## Connection Manager ##
# Manages the websocket for the frontend to listen to
class ConnectionManager:
	def __init__(self):
		self.active_connections: list[WebSocket] = []

	async def connect(self, websocket: WebSocket):
		await websocket.accept()
		self.active_connections.append(websocket)

	def disconnect(self, websocket: WebSocket):
		self.active_connections.remove(websocket)

	async def broadcast(self, data: dict):
		for connection in self.active_connections:
			await connection.send_json(data)


## Global Variables ##
url = "https://itunes.apple.com/lookup?upc="
manager = ConnectionManager()


## Fetch Functions ##
def albumLookup(bcode):
	try:
		# Making our url
		urlConst = url + bcode

		# Basic fetch
		res = requests.get(urlConst, timeout=10)
		data = res.json()

		# Formatting and grabbing data
		if data['resultCount'] == 0:
			return None

		# Displaying the data to the user
		album_info = data['results'][0]
		print(f"[>] al_in: {album_info}")
		return {
			"title": album_info.get('collectionName'),
			"artist": album_info.get('artistName'),
			"coverUrl": album_info.get("artworkUrl100"),
			"trackCount": album_info.get("trackCount"),
			"releaseDate": album_info.get("releaseDate"),
			"playedLast": album_info.get("playedLast"),
			"playCount": album_info.get("playCount"),
			"ean13": bcode
		}
	# Handle basic fetch errs
	except requests.exceptions.RequestException as e:
		print(f"[!] Fetch Err: {e}")

	# Handle malformed data
	except (KeyError, IndexError) as e:
		print(f"[!] Unexpected res Ouput: {e}")


## Camera Functions ##
def cameraLoop():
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
        	# Send to the databse
          db.saveAlbum(album_data)

          # Then send data to async event loop to broadcast via WebSocket
          asyncio.run_coroutine_threadsafe(manager.broadcast(album_data), loop)


## Fast API Functions ##
@app.on_event("startup")
def startup_event():
	# Turn these global for the app to use
  global loop
  loop = asyncio.get_running_loop()

  # Init our database
  db.init()

  # Run the scanner in a background thread
  t = threading.Thread(target=cameraLoop, daemon=True)
  t.start()

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
  return templates.TemplateResponse(request, "index.html")

@app.get("/collection", response_class=HTMLResponse)
def read_collection(request: Request):
	albums = db.getAllAlbums()

	return templates.TemplateResponse(request, "collection.html", {"albums": albums})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
  await manager.connect(websocket)

  try:
    while True:
      await websocket.receive_text() # Keep connection alive

  except WebSocketDisconnect:
    manager.disconnect(websocket)