from fastapi import APIRouter, Request, FastAPI, Request, Form, HTTPException, UploadFile, File
from fastapi.templating import Jinja2Templates
from pwdlib import PasswordHash
from shared_stuff import common_context
from fastapi.responses import RedirectResponse
from shared_stuff import templates

router = APIRouter(tags=['Состояние'])
password_hasher = PasswordHash.recommended()

@router.get('/profile')
def profile(request: Request):
    user = common_context(request)['user']
    print(common_context)
    if not user:
        return RedirectResponse('/login', status_code=303)
    return templates.TemplateResponse(request, 'profile.html')