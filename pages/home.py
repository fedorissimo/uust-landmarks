from fastapi import FastAPI, Request, HTTPException, APIRouter
import database
import os
from shared_stuff import templates



router = APIRouter(tags=['Состояние'])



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
PLACE_TYPES = ('Фастфуд', 'Национальная кухня', 'Столовая', 'Азиатская кухня', 'Пиццерия', 'Шаурма', 'Кофейня', 'Другое')

@router.get('/')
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