from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import database

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()

@router.post('/logout')
def logout(request: Request):
    database.db_delete_session(request.cookies.get('session_id'))
    response = RedirectResponse('/', status_code=303)
    response.delete_cookie('session_id')
    return response