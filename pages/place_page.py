from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
import database
from pwdlib import PasswordHash
from shared_stuff import get_cover, get_photos
from shared_stuff import templates

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()


@router.get('/places/{place_id}')
def place_page(request: Request, place_id: int):
    place, reviews = database.db_place(place_id)
    if place is None:
        raise HTTPException(404, 'Заведение не найдено')
    photos = get_photos(place_id)
    cover = get_cover(place_id)
    place['cover'] = cover or (photos.pop(0) if photos else '/static/img/no-cover.svg')
    return templates.TemplateResponse(request, 'place.html', context={
        'place': place, 'photos': photos, 'reviews': reviews
    })