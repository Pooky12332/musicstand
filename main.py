## Package Imports ##
from contextlib import asynccontextmanager
import asyncio
import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

## Local Imports ##
import database as db
from routers import pages, ws
from services.display import display
from services.scanner import cameraLoop


## Startup ##
@asynccontextmanager
async def lifespan(app: FastAPI):
	# Init our database
	db.init()

	# Start the LCD
	display.start()

	# Run the scanner in a background thread
	loop = asyncio.get_running_loop()
	threading.Thread(target=cameraLoop, args=(loop,), daemon=True).start()

	yield


## FastAPI App ##
app = FastAPI(lifespan=lifespan)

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

# Plug in the routers
app.include_router(pages.router)
app.include_router(ws.router)
