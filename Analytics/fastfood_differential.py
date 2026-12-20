import csv
import matplotlib.pyplot as plt

fastfood, july, november = [], [], []

with open('restaurants_visitors_july_november.csv', 'r', encoding='utf-8') as file:
    reader = csv.reader(file)
    c = 0
    for i in reader:
        if c == 0:
            c = 1
            continue
        fastfood.append((i[0]))
        july.append(float(i[1]))
        november.append(int(i[2]))


plt.title('Количество посетителей в фастфуде рядом с УГАТУ в июне и в ноябре')
plt.ylabel('Количество посетителей (чел.)')
plt.bar([i - 0.2 for i in range(len(fastfood))], july, width=0.4, label='Июль')
plt.bar([i + 0.2 for i in range(len(fastfood))], november, width=0.4, label='Ноябрь')
print(fastfood, november)
plt.xticks(list(range(len(fastfood))), fastfood)
plt.legend()
plt.show()
