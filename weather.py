import requests

from weather_token import WEATHER_TOKEN


def give_me_the_weather():
    url_ufa = f"http://api.openweathermap.org/geo/1.0/direct?q=Ufa&limit=5&appid={WEATHER_TOKEN}"
    response = requests.get(url_ufa, timeout=10)
    ufa = response.json()
    ufa_weather = f"https://api.openweathermap.org/data/2.5/weather?lat={ufa[0]['lat']}&lon={ufa[0]['lon']}&appid={WEATHER_TOKEN}"
    response = requests.get(ufa_weather, timeout=10)
    print(float(response.json()['main']['temp']) - 273)
    return round(float(response.json()['main']['temp']), 1) - 273