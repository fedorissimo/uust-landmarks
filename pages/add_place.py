from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
import database
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import os
from shared_stuff import templates

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()
PLACE_TYPES = ('Фастфуд', 'Национальная кухня', 'Столовая', 'Азиатская кухня', 'Пиццерия', 'Шаурма', 'Кофейня', 'Другое')

@router.get('/places/add')
def add_place_page(request: Request):
    return templates.TemplateResponse(request, 'add_place.html', {'types': PLACE_TYPES})


@router.post('/places/add')
def add_place(place_name: str = Form(), address: str = Form(), place_type: str = Form(),
              mid_cost: int = Form(), place_order_time: int = Form(), place_time: str = Form(''),
              place_description: str = Form(''), cover: UploadFile = File(),
              photos: list[UploadFile] = File([])):
    place_id = database.db_add_place(place_name, place_type, mid_cost, place_description,
                                     address, place_time, place_order_time)
    os.makedirs(f'media/photos/{place_id}', exist_ok=True)
    cover_name = cover.filename
    with open(f'media/covers/{place_id}{os.path.splitext(cover_name)[1]}', 'wb') as file:
        file.write(cover.file.read())
    for i in photos:
        if i.filename:
            with open(f'media/photos/{place_id}/{i.filename}', 'wb') as file:
                file.write(i.file.read())
    return RedirectResponse(f'/places/{place_id}', status_code=303)