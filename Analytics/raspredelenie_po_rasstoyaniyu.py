import csv
import matplotlib.pyplot as plt

distance, mid_price = [], []

with open('places_by_type.csv', 'r', encoding='utf-8') as file:
    reader = csv.reader(file)
    c = 0
    for i in reader:
        if c == 0:
            c = 1
            continue
        distance.append(i[2])
        mid_price.append(i[3])

dif_types = list(set(mid_price))
mid_price = sorted(mid_price)
distance = sorted(distance)

plt.title('Зависимость среднего чека от близости к универу')
plt.xlabel('Расстояние от корпуса (м)')
plt.ylabel('Средний чек (руб)')
plt.scatter(distance, mid_price)
plt.show()
