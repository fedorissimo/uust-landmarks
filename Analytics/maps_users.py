import csv
import matplotlib.pyplot as plt

year, maps_users, havka_places = [], [], []

with open('yandex_maps_and_havka_places.csv', 'r', encoding='utf-8') as file:
    reader = csv.reader(file)
    c = 0
    for i in reader:
        if c == 0:
            c = 1
            continue
        year.append((i[0]))
        maps_users.append(float(i[1]))
        havka_places.append(int(i[2]))

counts = iter(havka_places)
plt.title('Число пользователей Яндекс Карт (чел.)')
plt.xlabel('Год')
plt.ylabel('Количество пользователей (млн чел.)')
print(year, maps_users)
plt.plot(year, maps_users)
plt.show()