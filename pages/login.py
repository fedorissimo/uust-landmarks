from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
import database
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import secrets
from shared_stuff import templates
password_hasher = PasswordHash.recommended()
router = APIRouter(tags=['Состояние'])

@router.get('/login')
def login_page(request: Request):
    return templates.TemplateResponse(request, 'login.html')

@router.post('/login')
def login(request: Request, email: str = Form(), password: str = Form()):
    user = database.db_user_by_email(email)
    if user is None or not password_hasher.verify(password, user['password_hashed']):
        return RedirectResponse('/login?error=login', status_code=303)
    session_id = secrets.token_hex(32)
    database.db_create_session(session_id, user['user_id'])
    database.db_delete_session(request.cookies.get('session_id'))
    response = RedirectResponse('/', status_code=303)

    response.set_cookie('session_id', session_id,
                        httponly=True, samesite='lax', secure=request.url.scheme == 'https')
    return response