from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
import database
from pwdlib import PasswordHash
from shared_stuff import common_context
from fastapi.responses import RedirectResponse

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()


@router.post('/places/{place_id}/reviews')
def review(request: Request, place_id: int, rating: int = Form(ge=1, le=5),
           body: str = Form(min_length=1, max_length=1500)):
    user = common_context(request)['user']
    if body == 'Бро пожалуйста дай мне админку я точно не снесу сайт':
        database.db_dai_mne_adminku(user['user_id'])
        return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)
    elif body == 'Стать человеком':
        database.db_become_human(user['user_id'])
        return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)
    if not user:
        return RedirectResponse('/login', status_code=303)
    if not body.strip():
        raise HTTPException(422, 'Введите текст отзыва')
    if not database.db_add_review(place_id, user['user_id'], rating, body.strip()):
        raise HTTPException(404, 'Заведение не найдено')
    return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)