"""Additional authored questions. Rows: subject, topic, grades, prompt, answer, distractors."""
import hashlib
import random

# Grade ranges are inclusive. Each row tests a different concept within a topic.
ROWS = '''
russian|letters|1-4|В каком слове три слога?|Машина|Дом|Кот|Лес
russian|letters|2-4|В каком слове первый согласный мягкий?|Лиса|Дом|Сок|Кот
russian|spelling|1-4|Выберите правильно написанное слово.|Чайка|Чяйка|Чейка|Чайкя
russian|spelling|2-4|Какое слово проверяет согласную в слове «дуб»?|Дубы|Дупло|Дубок|Луб
russian|spelling|5-11|Как пишется слово в сочетании «… смотреть на дождь»?|Несмотря на|Не смотря на|Не смотряна|Несмотрия на
russian|spelling|5-11|Выберите написание: «в течение недели».|В течение|В течении|Втечении|Втечение
russian|parts-of-speech|2-7|Какая часть речи слово «зелёный» в сочетании «зелёный лист»?|Прилагательное|Существительное|Глагол|Наречие
russian|parts-of-speech|5-11|Какая часть речи слово «вчера»?|Наречие|Предлог|Глагол|Частица
russian|grammar|1-7|Какое слово отвечает на вопрос «кто?»?|Кот|Бежит|Красный|Быстро
russian|grammar|3-7|Какое слово стоит во множественном числе?|Деревья|Дерево|Стол|Лист
russian|sentence|1-4|Какой знак завершает предложение «Где мой портфель»?|Вопросительный знак|Точка|Запятая|Двоеточие
russian|sentence|5-11|Какой знак нужен между частями «Солнце село и стало прохладно»?|Запятая перед «и»|Точка после «солнце»|Дефис|Знак не нужен
russian|word-structure|2-7|Какой корень в слове «лесник»?|Лес|Лесник|Ник|Ик
russian|word-structure|4-7|Какая приставка в слове «подводный»?|Под-|Вод-|Ный|О
russian|morphology|5-11|Какой падеж в сочетании «к другу»?|Дательный|Родительный|Винительный|Творительный
russian|morphology|7-11|Как называется неизменяемая форма глагола «читать»?|Инфинитив|Причастие|Деепричастие|Наречие
russian|syntax|5-11|Как связаны части «Стемнело, потому что зашло солнце»?|Подчинительной связью|Сочинительной связью|Бессоюзной связью|Связи нет
russian|syntax|5-11|Сколько грамматических основ в предложении «Птицы поют, а дети слушают»?|Две|Одна|Три|Четыре
russian|vocabulary|1-11|Какое слово противоположно по значению слову «широкий»?|Узкий|Длинный|Глубокий|Высокий
russian|vocabulary|5-11|Какое выражение означает «очень быстро»?|Во весь дух|Время от времени|Ни свет ни заря|Рука об руку
russian|text-analysis|1-11|Прочитайте: «Лёд растаял на солнце. На дорожке появились лужи». Что произошло сначала?|Лёд растаял|Появились лужи|Начался снег|Выросли цветы
russian|text-analysis|4-11|«Сначала мы посадили семена. Через неделю появились всходы». Что связывает предложения?|Последовательность событий|Противопоставление|Сравнение размеров|Перечисление цветов
science|nature|1-4|Что относится к неживой природе?|Камень|Берёза|Бабочка|Кот
science|nature|2-4|Как называется превращение воды в лёд?|Замерзание|Испарение|Плавление|Кипение
science|plants-animals|1-4|Какое животное выкармливает детёнышей молоком?|Кошка|Карась|Лягушка|Стрекоза
science|plants-animals|2-4|Какую часть растения обычно посещают насекомые при сборе нектара?|Цветок|Корень|Кора|Стебель
science|human-health|1-4|Что полезно сделать перед едой?|Вымыть руки|Не спать ночью|Есть немытые фрукты|Пропустить завтрак
science|human-health|2-4|Какой орган помогает человеку дышать?|Лёгкие|Желудок|Печень|Почки
science|earth-space|1-4|Как называется спутник Земли?|Луна|Марс|Солнце|Венера
science|earth-space|3-4|Почему на Земле сменяются день и ночь?|Земля вращается вокруг оси|Луна закрывает Солнце каждую ночь|Солнце гаснет|Земля останавливается
science|seasons|1-4|Какое время года идёт после весны?|Лето|Осень|Зима|Ещё одна весна
science|seasons|2-4|Почему зимой во многих местах холоднее, чем летом?|Солнечные лучи падают под меньшим углом|Солнце исчезает|Земля перестаёт вращаться|Луна закрывает небо
science|ecosystems|1-4|Кто может питаться листьями дерева?|Гусеница|Камень|Снежинка|Песок
science|ecosystems|2-4|Что стоит сделать с мусором в лесу?|Унести и выбросить в контейнер|Оставить у дерева|Бросить в ручей|Спрятать в дупло
english|vocabulary|1-11|Как переводится слово «apple»?|Яблоко|Груша|Слива|Вишня
english|vocabulary|3-11|Как переводится «quiet»?|Тихий|Громкий|Быстрый|Дорогой
english|grammar|2-11|Выберите форму: She ___ happy.|is|am|are|be
english|grammar|4-11|Выберите форму: They ___ at school yesterday.|were|was|are be|is
english|pronunciation|1-5|Какая буква идёт после B в английском алфавите?|C|A|D|Z
english|pronunciation|2-5|С какой буквы начинается слово «book»?|B|P|D|M
english|everyday-english|3-11|Как вежливо сказать «Спасибо»?|Thank you|Good night|See you|I'm sorry
english|everyday-english|4-11|Как спросить «Который час?»|What time is it?|How old are you?|Where are you from?|What is your name?
english|reading|3-11|Прочитайте: «Anna has a blue bag». Какого цвета сумка?|Синего|Красного|Зелёного|Белого
english|reading|4-11|Прочитайте: «Ben walks to school». Как Бен добирается до школы?|Пешком|На поезде|На автобусе|На велосипеде
english|verbs|4-11|Выберите прошедшую форму «go».|went|goed|goes|going
english|verbs|6-11|Выберите форму: I have ___ my homework.|finished|finish|finishing|finishes
biology|cells|5-11|Какая часть клетки содержит наследственный материал у эукариот?|Ядро|Вакуоль|Клеточная стенка|Рибосома
biology|cells|7-11|Где синтезируются белки?|На рибосомах|В вакуолях|В клеточной стенке|В ядрышке
biology|plants|5-11|Какой орган поглощает воду из почвы?|Корень|Цветок|Плод|Лепесток
biology|plants|7-11|Какое вещество придаёт листьям зелёный цвет?|Хлорофилл|Гемоглобин|Меланин|Кератин
biology|animals|5-11|Какое животное относится к земноводным?|Лягушка|Воробей|Щука|Ящерица
biology|animals|7-11|Чем дышит большинство рыб?|Жабрами|Трахеями|Лёгкими|Кожей исключительно
biology|human-body|8-11|Какой орган перекачивает кровь?|Сердце|Печень|Желудок|Почка
biology|human-body|9-11|Где происходит газообмен в лёгких?|В альвеолах|В трахее|В бронхах|В диафрагме
biology|ecology|5-11|Кто является производителем в лесной пищевой цепи?|Зелёное растение|Лиса|Сова|Заяц
biology|ecology|7-11|Какую роль выполняют грибы-разрушители?|Разлагают органические остатки|Производят солнечный свет|Уничтожают воду|Создают кислород из азота
biology|genetics|9-11|Как называются разные варианты одного гена?|Аллели|Ткани|Органоиды|Ферменты
biology|genetics|9-11|Какая молекула хранит наследственную информацию?|ДНК|Крахмал|Целлюлоза|Глюкоза
biology|evolution|9-11|Что является материалом для естественного отбора?|Наследственная изменчивость|Только погода|Приобретённая привычка|Случайное движение
biology|evolution|9-11|Что изучают по ископаемым остаткам?|Историю жизни на Земле|Завтрашнюю погоду|Точное число всех облаков|Будущие мутации
physics|motion|7-11|В каких единицах СИ измеряют скорость?|м/с|Н|Дж|Па
physics|motion|7-11|Что показывает горизонтальный участок графика пути от времени?|Тело покоится|Скорость растёт|Масса уменьшается|Тело нагревается
physics|forces|7-11|В каких единицах измеряют силу?|Ньютонах|Джоулях|Ваттах|Паскалях
physics|forces|7-11|Какая сила препятствует скольжению поверхностей?|Сила трения|Сила Архимеда|Сила тяжести|Сила упругости
physics|pressure|7-11|Как вычисляют давление?|Сила делится на площадь|Площадь делится на силу|Масса умножается на объём|Путь делится на время
physics|pressure|7-11|В каких единицах СИ измеряют давление?|Паскаль|Ньютон|Джоуль|Ватт
physics|energy|7-11|В каких единицах измеряют работу?|Джоуль|Ампер|Паскаль|Вольт
physics|energy|7-11|Какая энергия связана с движением тела?|Кинетическая|Потенциальная|Химическая|Электрический заряд
physics|thermal|8-11|В каком направлении самопроизвольно передаётся теплота?|От горячего тела к холодному|От холодного к горячему|Только в вакууме|Только снизу вверх
physics|thermal|8-11|Что обычно происходит с металлом при нагревании?|Он расширяется|Его масса исчезает|Он всегда замерзает|Он перестаёт проводить тепло
physics|electricity|8-11|В каких единицах измеряют силу тока?|Ампер|Вольт|Ом|Джоуль
physics|electricity|8-11|Какой материал хорошо проводит электрический ток?|Медь|Резина|Сухое дерево|Стекло
physics|optics|8-11|Чему равен угол отражения света?|Углу падения|Удвоенному углу падения|Половине угла падения всегда|90 градусам всегда
physics|optics|8-11|Какое изображение даёт плоское зеркало?|Мнимое и прямое|Действительное и перевёрнутое|Всегда увеличенное|Всегда уменьшенное
physics|waves|9-11|В каких единицах измеряют частоту?|Герц|Метр|Ньютон|Джоуль
physics|waves|9-11|Может ли звук распространяться в вакууме?|Нет|Да, всегда|Только ночью|Только при нагревании
physics|modern|9-11|Какие частицы имеют отрицательный заряд?|Электроны|Протоны|Нейтроны|Альфа-частицы
physics|modern|9-11|Что показывает период полураспада?|Время распада половины исходных ядер|Температуру вещества|Массу одного электрона|Скорость света
'''


def authored_questions():
    for row in ROWS.strip().splitlines():
        subject, topic, grades, text, answer, *wrong = row.split('|')
        low, high = map(int, grades.split('-'))
        yield {'id': 'extra-' + hashlib.sha256(row.encode()).hexdigest()[:16],
               'subject': subject, 'topic': topic, 'classes': [low, high],
               'difficulty': 'basic' if high <= 4 else 'intermediate' if high <= 8 else 'advanced',
               'text': text, 'answer': answer, 'options': [answer, *wrong],
               'explanation': f'Правильный ответ: {answer}.'}


def numeric_questions():
    """A reproducible finite bank: IDs and answers agree across server workers."""
    rng = random.Random(72941)
    for grade in range(1, 12):
        topics = {'physics': ['motion', 'forces', 'pressure', 'energy', 'thermal', 'electricity', 'optics', 'waves', 'modern'],
                  'math': ['arithmetic', 'multiplication', 'word-problems', 'fractions', 'equations', 'integers', 'probability'],
                  'algebra': ['expressions', 'equations', 'functions', 'powers-roots', 'sequences', 'probability'],
                  'geometry': ['planimetry', 'areas', 'similarity', 'stereometry', 'vectors']}
        for subject, names in topics.items():
            if subject == 'math' and grade > 7 or subject == 'physics' and grade < 7 or subject not in ('math', 'physics') and grade < 8:
                continue
            for topic in names:
                for i in range(24):
                    a, b = rng.randint(1, 8 if grade == 1 else 12), rng.randint(1, 8 if grade == 1 else 12)
                    if subject == 'physics':
                        if topic == 'motion':
                            time = rng.randint(2, 8); speed = rng.randint(5, 20) * 2
                            text, ans = f'Тело движется {time} с со скоростью {speed} м/с. Какой путь оно пройдёт?', time * speed
                        elif topic == 'forces':
                            mass = rng.randint(2, 15); acceleration = rng.randint(2, 9)
                            text, ans = f'На тело массой {mass} кг действует сила. Какова она при ускорении {acceleration} м/с²?', mass * acceleration
                        elif topic == 'pressure':
                            force = rng.randint(2, 20) * 5; area = rng.randint(1, 5)
                            text, ans = f'Сила {force} Н действует на площадь {area} м². Найдите давление в Па.', force // area
                        elif topic == 'energy':
                            mass, height = rng.randint(1, 8), rng.randint(2, 12)
                            text, ans = f'Какова потенциальная энергия груза массой {mass} кг на высоте {height} м? g = 10 Н/кг.', mass * height * 10
                        elif topic == 'thermal':
                            mass, change = rng.randint(1, 5), rng.randint(2, 12)
                            text, ans = f'Сколько теплоты нужно для нагрева {mass} кг воды на {change} °C? c = 4200 Дж/(кг·°C).', mass * change * 4200
                        elif topic == 'electricity':
                            resistance, current = rng.randint(2, 12), rng.randint(2, 8)
                            text, ans = f'Какое напряжение на резисторе {resistance} Ом при токе {current} А?', resistance * current
                        elif topic == 'optics':
                            incidence = rng.randint(10, 80)
                            text, ans = f'Чему равен угол отражения при угле падения {incidence}°?', incidence
                        elif topic == 'waves':
                            frequency, wavelength = rng.randint(2, 12), rng.randint(2, 10)
                            text, ans = f'Волна имеет частоту {frequency} Гц и длину {wavelength} м. Найдите скорость в м/с.', frequency * wavelength
                        elif topic == 'modern':
                            half_life, periods = rng.randint(2, 10), rng.randint(1, 4)
                            text, ans = f'Период полураспада равен {half_life} минутам. Сколько минут пройдёт за {periods} периодов?', half_life * periods
                        else:
                            continue
                    elif topic == 'arithmetic':
                        if i % 3 == 0: text, ans = f'Сколько будет {a} + {b}?', a+b
                        elif i % 3 == 1: text, ans = f'Из {a+b} вычтите {a}.', b
                        else: text, ans = f'Какое число прибавили к {a}, если получили {a+b}?', b
                    elif topic == 'multiplication':
                        if i % 4 == 0: text, ans = f'{a} × {b} = ?', a*b
                        elif i % 4 == 1: text, ans = f'{a*b} ÷ {a} = ?', b
                        elif i % 4 == 2: text, ans = f'В {a} рядах по {b} стульев. Сколько стульев?', a*b
                        else: text, ans = f'Какое число умножили на {a}, если получили {a*b}?', b
                    elif topic == 'word-problems':
                        if i % 4 == 0: text, ans = f'У Оли {a+b} открыток. {a} она подарила. Сколько осталось?', b
                        elif i % 4 == 1: text, ans = f'В одной коробке {a} карандашей, в другой {b}. Сколько всего?', a+b
                        elif i % 4 == 2: text, ans = f'Автобус проехал {a} км и затем {b} км. Какой путь он прошёл?', a+b
                        else: text, ans = f'Купили {a} тетрадей по {b} рублей. Сколько заплатили?', a*b
                    elif topic == 'fractions':
                        if i % 4 == 0:
                            text, ans = f'Найдите половину числа {2*a}.', a
                        elif i % 4 == 1:
                            text, ans = f'Найдите четверть числа {4*a}.', a
                        elif i % 4 == 2:
                            text, ans = f'Какую часть числа {3*a} составляет {a}?', '1/3'
                        else:
                            text, ans = f'Сложите дроби {a}/12 и {b}/12. Укажите числитель суммы.', a+b
                    elif topic in ('equations', 'expressions', 'functions'):
                        if subject == 'math' and grade <= 2:
                            x = b; text, ans = f'Вставьте число: □ + {a} = {a+x}.', x
                        elif subject == 'math' and grade <= 4:
                            x = b; text, ans = f'Найдите x: x − {a} = {x}.', a+x
                        elif topic == 'functions' and grade >= 10:
                            x = b; text, ans = f'Для функции y = {a}x + {b} найдите y при x = {x}.', a*x+b
                        elif topic in ('equations', 'expressions') and grade >= 9:
                            x = b; other = max(1, a % 7 + 1)
                            text, ans = f'Уравнение x² − {x+other}x + {x*other} = 0. Укажите меньший корень.', min(x, other)
                        else:
                            x = b; text, ans = f'Найдите x: {a}x + {b} = {a*x+b}.', x
                    elif topic == 'integers':
                        if i % 4 == 0: text, ans = f'Вычислите: (−{a}) + {b}.', b-a
                        elif i % 4 == 1: text, ans = f'Найдите разность {b} − (−{a}).', b+a
                        elif i % 4 == 2: text, ans = f'Утром было −{a}°C, потеплело на {b}°C. Какова температура?', b-a
                        else: text, ans = f'Какое число находится на {a} единиц левее нуля?', -a
                    elif topic == 'powers-roots':
                        if i % 4 == 0: text, ans = f'Чему равен квадрат числа {a}?', a*a
                        elif i % 4 == 1: text, ans = f'Чему равен куб числа {a}?', a*a*a
                        elif i % 4 == 2: text, ans = f'Найдите √{a*a}.', a
                        else: text, ans = f'Вычислите {a}² − {b}².', a*a-b*b
                    elif topic == 'sequences':
                        text, ans = f'В арифметической прогрессии a₁ = {a}, d = {b}. Найдите a₄.', a+3*b
                    elif topic == 'probability':
                        if i % 4 == 0: text, ans = f'В коробке {a} красных и {b} синих шаров. Сколько шаров всего?', a+b
                        elif i % 4 == 1: text, ans = f'Какова вероятность орла при одном броске честной монеты?', '1/2'
                        elif i % 4 == 2: text, ans = f'Сколько чётных исходов у игрального кубика?', 3
                        else: text, ans = f'Из {a+b} фишек {a} красные. Какова вероятность достать красную?', f'{a}/{a+b}'
                    elif topic == 'areas':
                        if i % 4 == 0: text, ans = f'Найдите площадь прямоугольника со сторонами {a} и {b} см. Ответ в см².', a*b
                        elif i % 4 == 1: text, ans = f'Треугольник имеет основание {2*a} см и высоту {b} см. Найдите площадь.', a*b
                        elif i % 4 == 2: text, ans = f'Квадрат имеет сторону {a} см. Найдите площадь в см².', a*a
                        else: text, ans = f'Прямоугольник имеет площадь {a*b} см² и ширину {a} см. Найдите длину.', b
                    elif topic == 'planimetry':
                        if i % 3 == 0: text, ans = f'У прямоугольника стороны {a} и {b} см. Найдите периметр в см.', 2*(a+b)
                        elif i % 3 == 1: text, ans = f'Треугольник имеет углы {a*5}° и {b*5}°. Найдите третий угол.', 180-a*5-b*5
                        else: text, ans = f'Чему равна сумма углов четырёхугольника?', 360
                    elif topic == 'similarity':
                        text, ans = f'Сторону фигуры длиной {a} см увеличили в {b} раз. Какова новая длина в см?', a*b
                    elif topic == 'stereometry':
                        text, ans = f'Найдите объём прямоугольного параллелепипеда с рёбрами {a}, {b} и 2 см. Ответ в см³.', 2*a*b
                    elif topic == 'vectors':
                        text, ans = f'Найдите скалярное произведение векторов ({a}; 1) и ({b}; 1).', a*b+1
                    else:
                        continue
                    key = f'{subject}|{topic}|{grade}|{text}'
                    if isinstance(ans, int):
                        wrong = list(dict.fromkeys([ans+1, ans-1, ans+2, ans+5]))[:3]
                    else:
                        wrong = ['1/4', '1/3', '3/4'] if ans != '1/2' else ['1/4', '1/3', '3/4']
                    yield {'id': 'num-' + hashlib.sha256(key.encode()).hexdigest()[:16],
                           'subject': subject, 'topic': topic, 'classes': [grade, grade],
                           'difficulty': 'basic' if grade <= 4 else 'intermediate' if grade <= 8 else 'advanced',
                           'text': text, 'answer': str(ans), 'options': [str(ans), *map(str, wrong)],
                           'explanation': f'Правильный ответ: {ans}.'}
