from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

import database as db

router = APIRouter()
templates = Jinja2Templates(directory="templates")


## Home Page ##
@router.get("/", response_class=HTMLResponse)
def read_root(request: Request):
	recent = db.getRecentAlbums(4)

	return templates.TemplateResponse(request, "index.html", {"recent": recent})


## Collection Page ##
@router.get("/collection", response_class=HTMLResponse)
def read_collection(request: Request):
	albums = db.getAllAlbums()

	return templates.TemplateResponse(request, "collection.html", {"albums": albums})