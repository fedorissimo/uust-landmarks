import secrets
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pwdlib import PasswordHash
import database
import secrets

PLACE_TYPES = ('Фастфуд', 'Национальная кухня', "Столовая", "Азиатская кухня", "Пиццерия", "Шаурма", "Кофейня")

@asynccontextmanager
async def lifespan(app):
    database.db_init()
    yield


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
password_hasher = PasswordHash.recommended()


def common_context(request: Request):
    session_id = request.cookies.get("session_id")
    user = database.db_get_user_by_session(session_id) if session_id else None
    return {"user": user}


templates = Jinja2Templates(directory="templates", context_processors=[common_context])


@app.get('/ping')
def ping():
    return {'status': 'ok'}


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request, "home.html")


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")


@app.post('/register')
def register(name: str = Form(min_length=1, max_length=20),
             email: str = Form(),
             password: str = Form(min_length=1, max_length=25),
             repeat: str = Form(min_length=1, max_length=25)):
    if password != repeat:
        return RedirectResponse('/login?error=repeat#register', status_code=303)
    if database.db_check_if_email_used(email) != []:
        return RedirectResponse('/login?error=repeat#email', status_code=303)
    database.db_register(name, password_hasher.hash(password), email)
    return RedirectResponse('/login', status_code=303)


@app.post('/login')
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


@app.post('/logout')
def logout(request: Request):
    database.db_delete_session(request.cookies.get('session_id'))
    response = RedirectResponse('/', status_code=303)
    response.delete_cookie('session_id')
    return response


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)
