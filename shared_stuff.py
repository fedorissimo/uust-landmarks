import os
from fastapi import Request
from fastapi.templating import Jinja2Templates
from weather import give_me_the_weather
import database


PLACE_TYPES = ('Фастфуд', 'Национальная кухня', 'Столовая', 'Азиатская кухня', 'Пиццерия', 'Шаурма', 'Кофейня', 'Другое')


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