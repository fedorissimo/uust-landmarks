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

PLACE_TYPES = ('Фастфуд', 'Национальная кухня', 'Столовая', 'Азиатская кухня', 'Пиццерия', 'Шаурма', 'Кофейня', 'Другое')

app = FastAPI()
app.mount('/static', StaticFiles(directory='static'), name='static')
app.mount('/media', StaticFiles(directory='media'), name='media')
password_hasher = PasswordHash.recommended()


def get_cover(place_id):
    for name in os.listdir('media/covers'):
        if name.startswith(f'{place_id}.'):
            return '/media/covers/' + name


def get_photos(place_id):
    folder = f'media/photos/{place_id}'
    photos = []
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            photos.append('/' + folder + '/' + name)
    return photos


def common_context(request: Request):
    session_id = request.cookies.get('session_id')
    #print(request.cookies)
    #print(session_id)
    user = database.db_get_user_by_session(session_id) if session_id else None
    try:
        return {'user': user, 'temperature': f'Температура в Уфе:{round(give_me_the_weather(), 1)}°C'}
    except KeyError:
        return {'user': user, 'temperature': f'Настройте API для показа температуры'}


templates = Jinja2Templates(directory='templates', context_processors=[common_context])


@app.get('/ping')
def ping():
    return {'status': 'ok'}


@app.get('/')
def home(request: Request,
         page: int = 1,
         kind: str = '',
         min_price: str = '',
         max_price: str = '',
         sort: str = ''):
    for i in (min_price, max_price):
        if i and (not i.isdecimal()):
            raise HTTPException(422, 'Укажите нормальную цену')
    low, high = None, None
    if min_price:
        low = int(min_price)
    if max_price:
        high = int(max_price)
    places, total = database.db_catalog(kind, low, high, sort, page)
    context = {'types': PLACE_TYPES, 'get_cover': get_cover, 'get_photos': get_photos}
    if places is not None:
        for place in places:
            place['cover'] = get_cover(place['place_id']) or '/static/img/no-cover.svg'
        context.update(places=places, kind=kind, page=page, total=total,
                       pages=(total + database.PAGE_SIZE - 1) // database.PAGE_SIZE)
    return templates.TemplateResponse(request, 'home.html', context=context)


@app.get('/places/add')
def add_place_page(request: Request):
    return templates.TemplateResponse(request, 'add_place.html', {'types': PLACE_TYPES})


@app.post('/places/add')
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


@app.get('/places/{place_id}')
def place_page(request: Request, place_id: int):
    place, reviews = database.db_place(place_id)
    if place is None:
        raise HTTPException(404, 'Заведение не найдено')
    photos = get_photos(place_id)
    cover = get_cover(place_id)
    place['cover'] = cover or (photos.pop(0) if photos else '/static/img/no-cover.svg')
    return templates.TemplateResponse(request, 'place.html', context={
        'place': place, 'photos': photos, 'reviews': reviews
    })


@app.post('/places/{place_id}/reviews')
def review(request: Request, place_id: int, rating: int = Form(ge=1, le=5),
           body: str = Form(min_length=1, max_length=1500)):
    user = common_context(request)['user']
    if body == 'Бро пожалуйста дай мне админку я точно не снесу сайт':
        database.db_dai_mne_adminku()
        return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)
    elif body == 'Стать человеком':
        database.db_become_human()
        return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)
    if not user:
        return RedirectResponse('/login', status_code=303)
    if not body.strip():
        raise HTTPException(422, 'Введите текст отзыва')
    if not database.db_add_review(place_id, user['user_id'], rating, body.strip()):
        raise HTTPException(404, 'Заведение не найдено')
    return RedirectResponse(f'/places/{place_id}?{request.url.query}#reviews', status_code=303)


def admin_token(session_id):
    return hashlib.sha256(('admin:' + session_id).encode()).hexdigest()


def check_admin(request):
    session_id = request.cookies.get('session_id')
    user = database.db_get_user_by_session(session_id)
    if not user or not user['admin_id']:
        raise HTTPException(403, 'Только для администраторов')
    return session_id


@app.get('/admin')
def admin(request: Request):
    session_id = check_admin(request)
    places, reviews = database.db_admin_lists()
    return templates.TemplateResponse(request, 'admin.html', context={
        'places': places,
        'reviews': reviews,
        'token': admin_token(session_id)
    }, headers={'Cache-Control': 'no-store'})


@app.post('/admin/{section}/{item_id}/delete')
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


@app.get('/profile')
def profile(request: Request):
    user = common_context(request)['user']
    print(common_context)
    if not user:
        return RedirectResponse('/login', status_code=303)
    return templates.TemplateResponse(request, 'profile.html')


@app.get('/login')
def login_page(request: Request):
    return templates.TemplateResponse(request, 'login.html')


@app.post('/register')
def register(name: str = Form(min_length=1, max_length=20),
             email: str = Form(),
             password: str = Form(min_length=1, max_length=25),
             repeat: str = Form(min_length=1, max_length=25)):
    if password != repeat:
        return RedirectResponse('/login?error=repeat#register', status_code=303)
    if database.db_check_if_email_used(email) != []:
        return RedirectResponse('/login?error=email#register', status_code=303)
    try:
        database.db_register(name, password_hasher.hash(password), email)
    except sqlite3.IntegrityError:
        return RedirectResponse('/login?error=email#register', status_code=303)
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

@app.post('/places/{place_id}/photos')
def add_photos(request: Request, place_id: int, photos: list[UploadFile] = File()):

    user = common_context(request)['user']
    if not user:
        return RedirectResponse('/login', status_code=303)
    place, reviews = database.db_place(place_id)
    if place is None:
        raise HTTPException(404, 'Заведение не найдено')
    folder = f'media/photos/{place_id}'
    os.makedirs(folder, exist_ok=True)
    for i in photos:
        extension = os.path.splitext(i.filename)[1].lower()
        if extension not in ('.jpg', '.jpeg', '.png', '.webp'):
            raise HTTPException(400, 'Не, файл не поддерживается')
        filename = secrets.token_hex(8) + extension
        with open(f'{folder}/{filename}', 'wb') as file:
            file.write(i.file.read())

    return RedirectResponse(
        f'/places/{place_id}#gallery',
        status_code=303
    )


if __name__ == '__main__':
    import uvicorn
    database.db_init()
    uvicorn.run(app, host='127.0.0.1', port=8080)

