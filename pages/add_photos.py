from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import database
from shared_stuff import common_context
import os, secrets

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()


@router.post('/places/{place_id}/photos')
def add_photos(request: Request, place_id: int, photos: list[UploadFile] = File()):

    user = common_context(request)['user']
    if not user:
        return RedirectResponse('/login', status_code=303)
    place, reviews = database.db_place(place_id)
    if place is None:
        raise HTTPException(404, 'Заведение не найдено')
    folder = f'media/photos/{place_id}'
    os.makedirs(folder, exist_ok=True)
    for i in photos:
        extension = os.path.splitext(i.filename)[1].lower()
        if extension not in ('.jpg', '.jpeg', '.png', '.webp'):
            raise HTTPException(400, 'Не, файл не поддерживается')
        filename = secrets.token_hex(8) + extension
        with open(f'{folder}/{filename}', 'wb') as file:
            file.write(i.file.read())

    return RedirectResponse(
        f'/places/{place_id}#gallery',
        status_code=303
    )