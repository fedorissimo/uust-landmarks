import os
import hashlib
import secrets
import sqlite3

from weather import give_me_the_weather
from fastapi import FastAPI, Request, Form, HTTPException, UploadFile, File
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pwdlib import PasswordHash
import database
from pages.home import router as home_router
from pages.login import router as login_router
from pages.register import router as register_router
from pages.add_place import router as add_place_router
from pages.place_page import router as place_page_router
from pages.review import router as review_router
from pages.admin import router as admin_router
from pages.profile import router as profile_router
from pages.logout import router as logout_router
from pages.add_photos import router as add_photos_router
from pages.ping import router as ping_router


PLACE_TYPES = ('Фастфуд', 'Национальная кухня', 'Столовая', 'Азиатская кухня', 'Пиццерия', 'Шаурма', 'Кофейня', 'Другое')

app = FastAPI()
app.mount('/static', StaticFiles(directory='static'), name='static')
app.mount('/media', StaticFiles(directory='media'), name='media')
app.include_router(home_router)
app.include_router(login_router)
app.include_router(register_router)
app.include_router(add_place_router)
app.include_router(place_page_router)
app.include_router(review_router)
app.include_router(admin_router)
app.include_router(profile_router)
app.include_router(logout_router)
app.include_router(add_photos_router)
app.include_router(ping_router) #Почему бы и нет
password_hasher = PasswordHash.recommended()



if __name__ == '__main__':
    import uvicorn
    database.db_init()
    uvicorn.run(app, host='127.0.0.1', port=8080)

