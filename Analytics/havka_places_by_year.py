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
plt.title('Число заведений общепита в радиусе 500м от УГАТУ')
plt.xlabel('Год')
plt.ylabel('Количество заведений')
print(year, havka_places)
plt.plot(year, havka_places)
plt.show()