from fastapi import FastAPI
from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from pages.ping import router as ping_router
from pages.login import router as login_router
from pages.home import router as home_router
from fastapi.staticfiles import StaticFiles
import database
from pwdlib import PasswordHash

templates = Jinja2Templates(directory="templates")
app = FastAPI()
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)
#app.include_router(ping_router)
#app.include_router(login_router)
#app.include_router(home_router)
@app.get('/ping')
def ping():
    return {'status': 'ok'}


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request, "home.html")

@app.get("/login")
def login(request: Request):
    return templates.TemplateResponse(request, "login.html")


@app.post('/register')
def register(name: str=Form(min_length=3, max_length=20),
          email: str=Form(),
          password: str=Form(min_length=8, max_length=25),
          repeat: str=Form(min_length=8, max_length=25)):
    password_hasher = PasswordHash.recommended()

    database.db_register(name, password_hasher.hash(password), email)


if __name__ == '__main__':
    import uvicorn
    database.db_init()
    uvicorn.run(app, host="127.0.0.1", port=8080)