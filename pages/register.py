from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
from fastapi.templating import Jinja2Templates
import database
from pwdlib import PasswordHash
from fastapi.responses import RedirectResponse
import sqlite3

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()

@router.post('/register')
def register(name: str = Form(min_length=6, max_length=20),
             email: str = Form(),
             password: str = Form(min_length=6, max_length=25),
             repeat: str = Form(min_length=6, max_length=25)):
    if password != repeat:
        return RedirectResponse('/login?error=repeat#register', status_code=303)
    if database.db_check_if_email_used(email) != []:
        return RedirectResponse('/login?error=email#register', status_code=303)
    try:
        database.db_register(name, password_hasher.hash(password), email)
    except sqlite3.IntegrityError:
        return RedirectResponse('/login?error=email#register', status_code=303)
    return RedirectResponse('/login', status_code=303)