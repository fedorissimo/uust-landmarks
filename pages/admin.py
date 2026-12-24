from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
import database
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import hashlib, secrets
from shared_stuff import templates

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()




def admin_token(session_id):
    return hashlib.sha256(('admin:' + session_id).encode()).hexdigest()


def check_admin(request):
    session_id = request.cookies.get('session_id')
    user = database.db_get_user_by_session(session_id)
    if not user or not user['admin_id']:
        raise HTTPException(403, 'Только для администраторов')
    return session_id


@router.get('/admin')
def admin(request: Request):
    session_id = check_admin(request)
    places, reviews = database.db_admin_lists()
    return templates.TemplateResponse(request, 'admin.html', context={
        'places': places,
        'reviews': reviews,
        'token': admin_token(session_id)
    }, headers={'Cache-Control': 'no-store'})


@router.post('/admin/{section}/{item_id}/delete')
def admin_delete(request: Request, section: str, item_id: int, token: str = Form('')):
    session_id = check_admin(request)
    if not secrets.compare_digest(token.encode(), admin_token(session_id).encode()):
        raise HTTPException(403, 'Обновите админ панель')
    if section == 'reviews':
        deleted = database.db_delete_review(item_id)
    elif section == 'places':
        deleted = database.db_delete_place(item_id)
    else:
        raise HTTPException(404, 'Раздел не найден')

    if not deleted:
        raise HTTPException(404, 'Запись не найдена')
    return RedirectResponse('/admin#' + section, status_code=303)