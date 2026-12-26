from flask import Flask, jsonify, render_template, request
import json
import random
import inspect
from pathlib import Path
from practice_bank import authored_questions, numeric_questions

app = Flask(__name__)
BASE = Path(__file__).parent


def load_json(name):
    return json.loads((BASE / 'data' / name).read_text(encoding='utf-8'))


# Every topic offered in data/topics.json has at least one matching practice
# question. Correct answers and explanations are only returned after checking.
QUESTIONS = [
    {"id":"alg-expr-8","subject":"algebra","topic":"expressions","classes":[8,8],"difficulty":"intermediate","text":"Упростите выражение: 3(2x − 1) − 4x.","options":["2x − 3","2x + 3","10x − 3","6x − 7"],"answer":"2x − 3","explanation":"Раскрываем скобки и приводим подобные: 6x − 3 − 4x = 2x − 3."},
    {"id":"alg-expr-9","subject":"algebra","topic":"expressions","classes":[9,9],"difficulty":"advanced","text":"Разложите на множители: x² − 9.","options":["(x − 3)(x + 3)","(x − 9)(x + 1)","(x − 3)²","x(x − 9)"],"answer":"(x − 3)(x + 3)","explanation":"Это разность квадратов: a² − b² = (a − b)(a + b)."},
    {"id":"alg-expr-10","subject":"algebra","topic":"expressions","classes":[10,11],"difficulty":"advanced","text":"Упростите: (a² − b²)/(a − b), если a ≠ b.","options":["a + b","a − b","a² + b²","1"],"answer":"a + b","explanation":"Разложим числитель: a² − b² = (a − b)(a + b); сокращаем на a − b."},
    {"id":"alg-eq-8","subject":"algebra","topic":"equations","classes":[8,8],"difficulty":"intermediate","text":"Решите уравнение: 4x − 7 = 13.","options":["3","4","5","6"],"answer":"5","explanation":"4x = 20, значит x = 5."},
    {"id":"alg-eq-9","subject":"algebra","topic":"equations","classes":[9,9],"difficulty":"advanced","text":"Решите уравнение: x² − 7x + 12 = 0.","options":["2 и 6","3 и 4","−3 и −4","1 и 12"],"answer":"3 и 4","explanation":"x² − 7x + 12 = (x − 3)(x − 4), поэтому корни 3 и 4."},
    {"id":"alg-eq-10","subject":"algebra","topic":"equations","classes":[10,11],"difficulty":"advanced","text":"Решите уравнение: log₂(x − 1) = 3.","options":["7","8","9","10"],"answer":"9","explanation":"x − 1 = 2³ = 8, откуда x = 9; условие x > 1 выполнено."},
    {"id":"alg-func-8","subject":"algebra","topic":"functions","classes":[8,8],"difficulty":"intermediate","text":"Найдите значение y = 2x + 1 при x = 3.","options":["5","6","7","9"],"answer":"7","explanation":"Подставим x = 3: y = 2 × 3 + 1 = 7."},
    {"id":"alg-func-9","subject":"algebra","topic":"functions","classes":[9,9],"difficulty":"advanced","text":"Найдите нули функции y = x² − 4.","options":["−2 и 2","−4 и 4","0 и 4","Только 2"],"answer":"−2 и 2","explanation":"Приравниваем к нулю: x² − 4 = (x − 2)(x + 2) = 0."},
    {"id":"alg-func-10","subject":"algebra","topic":"functions","classes":[10,11],"difficulty":"advanced","text":"Найдите производную функции f(x) = x³ − 2x.","options":["3x² − 2","x² − 2","3x − 2","x³/3 − x²"],"answer":"3x² − 2","explanation":"По правилу степенной функции (xⁿ)' = nxⁿ⁻¹, поэтому f'(x) = 3x² − 2."},
    {"id":"alg-pow-8","subject":"algebra","topic":"powers-roots","classes":[8,8],"difficulty":"intermediate","text":"Чему равно √144?","options":["10","11","12","14"],"answer":"12","explanation":"12² = 144, следовательно √144 = 12."},
    {"id":"alg-pow-9","subject":"algebra","topic":"powers-roots","classes":[9,9],"difficulty":"advanced","text":"Упростите: √50.","options":["5√2","2√5","25√2","10√5"],"answer":"5√2","explanation":"√50 = √(25 × 2) = 5√2."},
    {"id":"alg-pow-10","subject":"algebra","topic":"powers-roots","classes":[10,11],"difficulty":"advanced","text":"Вычислите: log₃81.","options":["3","4","9","27"],"answer":"4","explanation":"3⁴ = 81, значит log₃81 = 4."},
    {"id":"alg-seq-9","subject":"algebra","topic":"sequences","classes":[9,9],"difficulty":"advanced","text":"Найдите 10-й член арифметической прогрессии 3, 7, 11, …","options":["35","39","40","43"],"answer":"39","explanation":"Разность равна 4; a₁₀ = 3 + 9 × 4 = 39."},
    {"id":"alg-seq-10","subject":"algebra","topic":"sequences","classes":[10,11],"difficulty":"advanced","text":"Найдите сумму первых 5 членов геометрической прогрессии 2, 6, 18, …","options":["120","121","242","486"],"answer":"242","explanation":"S₅ = 2(3⁵ − 1)/(3 − 1) = 242."},
    {"id":"alg-prob-8","subject":"algebra","topic":"probability","classes":[8,8],"difficulty":"intermediate","text":"Какова вероятность выпадения чётного числа при броске обычного кубика?","options":["1/6","1/3","1/2","2/3"],"answer":"1/2","explanation":"Чётные результаты: 2, 4, 6; вероятность равна 3/6 = 1/2."},
    {"id":"alg-prob-9","subject":"algebra","topic":"probability","classes":[9,9],"difficulty":"advanced","text":"Сколько различных двухзначных кодов можно составить из цифр 1, 2, 3 без повторения?","options":["3","6","9","12"],"answer":"6","explanation":"Для первой позиции 3 варианта, для второй — 2: 3 × 2 = 6."},
    {"id":"alg-prob-10","subject":"algebra","topic":"probability","classes":[10,11],"difficulty":"advanced","text":"В коробке 3 красных и 2 синих шара. Какова вероятность вынуть два красных шара подряд без возвращения?","options":["1/5","3/10","1/2","3/5"],"answer":"3/10","explanation":"Вероятность равна (3/5) × (2/4) = 6/20 = 3/10."},
    {"id":"geo-plan-8","subject":"geometry","topic":"planimetry","classes":[8,8],"difficulty":"intermediate","text":"Чему равна сумма углов треугольника?","options":["90°","180°","270°","360°"],"answer":"180°","explanation":"Сумма внутренних углов любого треугольника равна 180°."},
    {"id":"geo-plan-9","subject":"geometry","topic":"planimetry","classes":[9,9],"difficulty":"advanced","text":"В равнобедренном треугольнике угол при вершине равен 40°. Чему равен каждый угол при основании?","options":["40°","60°","70°","80°"],"answer":"70°","explanation":"Углы при основании равны и в сумме дают 180° − 40° = 140°, поэтому каждый равен 70°."},
    {"id":"geo-plan-10","subject":"geometry","topic":"planimetry","classes":[10,11],"difficulty":"advanced","text":"Вписанный угол опирается на дугу 100°. Чему равен угол?","options":["25°","50°","100°","200°"],"answer":"50°","explanation":"Вписанный угол равен половине градусной меры дуги, на которую он опирается."},
    {"id":"geo-area-8","subject":"geometry","topic":"areas","classes":[8,8],"difficulty":"intermediate","text":"Найдите площадь треугольника с основанием 10 см и высотой 6 см.","options":["16 см²","30 см²","60 см²","120 см²"],"answer":"30 см²","explanation":"S = основание × высота / 2 = 10 × 6 / 2 = 30 см²."},
    {"id":"geo-area-9","subject":"geometry","topic":"areas","classes":[9,9],"difficulty":"advanced","text":"Найдите площадь круга радиусом 3 см.","options":["3π см²","6π см²","9π см²","12π см²"],"answer":"9π см²","explanation":"Площадь круга S = πr² = 9π см²."},
    {"id":"geo-area-10","subject":"geometry","topic":"areas","classes":[10,11],"difficulty":"advanced","text":"Найдите площадь равностороннего треугольника со стороной 4 см.","options":["4√3 см²","8√3 см²","16 см²","12 см²"],"answer":"4√3 см²","explanation":"Площадь равностороннего треугольника S = a²√3/4 = 16√3/4 = 4√3 см²."},
    {"id":"geo-sim-8","subject":"geometry","topic":"similarity","classes":[8,8],"difficulty":"intermediate","text":"Стороны двух подобных треугольников относятся как 2:3. Чему равно отношение их площадей?","options":["2:3","4:9","8:27","3:2"],"answer":"4:9","explanation":"Отношение площадей подобных фигур равно квадрату коэффициента подобия: 2²:3² = 4:9."},
    {"id":"geo-sim-9","subject":"geometry","topic":"similarity","classes":[9,9],"difficulty":"advanced","text":"Тень дерева 6 м, тень шеста высотой 2 м — 1,5 м. Какова высота дерева?","options":["6 м","8 м","9 м","12 м"],"answer":"8 м","explanation":"Из подобия треугольников h/6 = 2/1,5, откуда h = 8 м."},
    {"id":"geo-sim-10","subject":"geometry","topic":"similarity","classes":[10,11],"difficulty":"advanced","text":"Во сколько раз изменится площадь квадрата, если его сторону увеличить в 3 раза?","options":["В 3 раза","В 6 раз","В 9 раз","В 27 раз"],"answer":"В 9 раз","explanation":"Площадь зависит от квадрата стороны: 3² = 9."},
    {"id":"geo-stereo-10","subject":"geometry","topic":"stereometry","classes":[10,11],"difficulty":"advanced","text":"Найдите объём цилиндра радиусом 2 см и высотой 5 см.","options":["10π см³","20π см³","25π см³","40π см³"],"answer":"20π см³","explanation":"V = πr²h = π × 2² × 5 = 20π см³."},
    {"id":"geo-vector-9","subject":"geometry","topic":"vectors","classes":[9,9],"difficulty":"advanced","text":"Чему равна длина вектора (3; 4)?","options":["4","5","7","25"],"answer":"5","explanation":"Длина равна √(3² + 4²) = √25 = 5."},
    {"id":"geo-vector-10","subject":"geometry","topic":"vectors","classes":[10,11],"difficulty":"advanced","text":"Найдите скалярное произведение векторов a = (1; 2) и b = (3; 4).","options":["8","10","11","14"],"answer":"11","explanation":"a·b = 1 × 3 + 2 × 4 = 11."},
    {"id":"phy-motion-7","subject":"physics","topic":"motion","classes":[7,7],"difficulty":"intermediate","text":"Автомобиль проехал 120 км за 2 часа. Какова его средняя скорость?","options":["40 км/ч","50 км/ч","60 км/ч","240 км/ч"],"answer":"60 км/ч","explanation":"Скорость равна пути, делённому на время: 120 ÷ 2 = 60 км/ч."},
    {"id":"phy-motion-8","subject":"physics","topic":"motion","classes":[8,8],"difficulty":"intermediate","text":"Тело движется со скоростью 5 м/с в течение 12 с. Какой путь оно пройдёт?","options":["17 м","60 м","2,4 м","120 м"],"answer":"60 м","explanation":"s = vt = 5 × 12 = 60 м."},
    {"id":"phy-motion-9","subject":"physics","topic":"motion","classes":[9,9],"difficulty":"advanced","text":"Автомобиль разгоняется от 10 до 30 м/с за 5 с. Чему равно ускорение?","options":["2 м/с²","4 м/с²","6 м/с²","8 м/с²"],"answer":"4 м/с²","explanation":"a = (v − v₀)/t = (30 − 10)/5 = 4 м/с²."},
    {"id":"phy-motion-10","subject":"physics","topic":"motion","classes":[10,11],"difficulty":"advanced","text":"Тело начинает движение из состояния покоя с ускорением 2 м/с². Какой путь оно пройдёт за 4 с?","options":["8 м","16 м","24 м","32 м"],"answer":"16 м","explanation":"При равномерном ускорении из покоя s = at²/2 = 2 × 16 / 2 = 16 м."},
    {"id":"phy-forces-7","subject":"physics","topic":"forces","classes":[7,7],"difficulty":"intermediate","text":"Чему равна сила тяжести для тела массой 2 кг? Считайте g ≈ 10 Н/кг.","options":["2 Н","5 Н","20 Н","200 Н"],"answer":"20 Н","explanation":"F = mg = 2 × 10 = 20 Н."},
    {"id":"phy-forces-8","subject":"physics","topic":"forces","classes":[8,8],"difficulty":"intermediate","text":"На тело массой 3 кг действует сила 12 Н. Каково его ускорение?","options":["3 м/с²","4 м/с²","9 м/с²","36 м/с²"],"answer":"4 м/с²","explanation":"По второму закону Ньютона a = F/m = 12/3 = 4 м/с²."},
    {"id":"phy-forces-9","subject":"physics","topic":"forces","classes":[9,9],"difficulty":"advanced","text":"Какова сила тяжести тела массой 5 кг при g = 9,8 Н/кг?","options":["14,8 Н","49 Н","50 Н","98 Н"],"answer":"49 Н","explanation":"F = mg = 5 × 9,8 = 49 Н."},
    {"id":"phy-forces-10","subject":"physics","topic":"forces","classes":[10,11],"difficulty":"advanced","text":"Какова центростремительная сила для тела массой 2 кг, движущегося со скоростью 6 м/с по окружности радиусом 3 м?","options":["12 Н","18 Н","24 Н","36 Н"],"answer":"24 Н","explanation":"F = mv²/r = 2 × 36 / 3 = 24 Н."},
    {"id":"phy-pressure-7","subject":"physics","topic":"pressure","classes":[7,7],"difficulty":"intermediate","text":"Сила 100 Н действует на площадь 2 м². Чему равно давление?","options":["50 Па","100 Па","200 Па","500 Па"],"answer":"50 Па","explanation":"p = F/S = 100/2 = 50 Па."},
    {"id":"phy-pressure-8","subject":"physics","topic":"pressure","classes":[8,8],"difficulty":"intermediate","text":"Какое давление создаёт столб воды высотой 2 м? Считайте ρ = 1000 кг/м³ и g = 10 Н/кг.","options":["2 000 Па","10 000 Па","20 000 Па","200 000 Па"],"answer":"20 000 Па","explanation":"p = ρgh = 1000 × 10 × 2 = 20 000 Па."},
    {"id":"phy-pressure-9","subject":"physics","topic":"pressure","classes":[9,9],"difficulty":"advanced","text":"Какова выталкивающая сила для вытесненных 0,002 м³ воды? Считайте ρ = 1000 кг/м³ и g = 10 Н/кг.","options":["2 Н","10 Н","20 Н","200 Н"],"answer":"20 Н","explanation":"По закону Архимеда Fₐ = ρgV = 1000 × 10 × 0,002 = 20 Н."},
    {"id":"phy-pressure-10","subject":"physics","topic":"pressure","classes":[10,11],"difficulty":"advanced","text":"Как изменится давление идеального газа при постоянной температуре, если его объём уменьшить в 2 раза?","options":["Уменьшится в 2 раза","Не изменится","Увеличится в 2 раза","Увеличится в 4 раза"],"answer":"Увеличится в 2 раза","explanation":"По закону Бойля — Мариотта при постоянной температуре pV = const: уменьшение объёма вдвое удваивает давление."},
    {"id":"phy-energy-7","subject":"physics","topic":"energy","classes":[7,7],"difficulty":"intermediate","text":"Какую работу совершает сила 10 Н при перемещении тела на 3 м по её направлению?","options":["13 Дж","30 Дж","3 Дж","0,3 Дж"],"answer":"30 Дж","explanation":"A = Fs = 10 × 3 = 30 Дж."},
    {"id":"phy-energy-8","subject":"physics","topic":"energy","classes":[8,8],"difficulty":"intermediate","text":"Какова потенциальная энергия груза массой 2 кг на высоте 5 м? Считайте g = 10 Н/кг.","options":["10 Дж","25 Дж","100 Дж","200 Дж"],"answer":"100 Дж","explanation":"Eₚ = mgh = 2 × 10 × 5 = 100 Дж."},
    {"id":"phy-energy-9","subject":"physics","topic":"energy","classes":[9,9],"difficulty":"advanced","text":"Какова кинетическая энергия тела массой 4 кг при скорости 3 м/с?","options":["6 Дж","12 Дж","18 Дж","36 Дж"],"answer":"18 Дж","explanation":"Eₖ = mv²/2 = 4 × 9 / 2 = 18 Дж."},
    {"id":"phy-energy-10","subject":"physics","topic":"energy","classes":[10,11],"difficulty":"advanced","text":"Какую мощность развивает двигатель, совершивший работу 600 Дж за 20 с?","options":["20 Вт","30 Вт","120 Вт","12 000 Вт"],"answer":"30 Вт","explanation":"Мощность N = A/t = 600/20 = 30 Вт."},
    {"id":"phy-thermal-8","subject":"physics","topic":"thermal","classes":[8,8],"difficulty":"intermediate","text":"Какое количество теплоты нужно, чтобы нагреть 1 кг воды на 10 °C? c = 4200 Дж/(кг·°C).","options":["420 Дж","4 200 Дж","42 000 Дж","420 000 Дж"],"answer":"42 000 Дж","explanation":"Q = cmΔt = 4200 × 1 × 10 = 42 000 Дж."},
    {"id":"phy-thermal-9","subject":"physics","topic":"thermal","classes":[9,9],"difficulty":"advanced","text":"Сколько теплоты выделится при охлаждении 2 кг воды на 5 °C? c = 4200 Дж/(кг·°C).","options":["4 200 Дж","21 000 Дж","42 000 Дж","84 000 Дж"],"answer":"42 000 Дж","explanation":"|Q| = cmΔt = 4200 × 2 × 5 = 42 000 Дж."},
    {"id":"phy-thermal-10","subject":"physics","topic":"thermal","classes":[10,11],"difficulty":"advanced","text":"В каком направлении самопроизвольно передаётся теплота?","options":["От холодного тела к горячему","От горячего тела к холодному","Только в вакууме","В любом направлении без обмена энергией"],"answer":"От горячего тела к холодному","explanation":"Тепло самопроизвольно передаётся от более нагретого тела к менее нагретому."},
    {"id":"phy-electric-8","subject":"physics","topic":"electricity","classes":[8,8],"difficulty":"intermediate","text":"Какой ток течёт через резистор 6 Ом при напряжении 12 В?","options":["0,5 А","2 А","6 А","72 А"],"answer":"2 А","explanation":"По закону Ома I = U/R = 12/6 = 2 А."},
    {"id":"phy-electric-9","subject":"physics","topic":"electricity","classes":[9,9],"difficulty":"advanced","text":"Какова мощность прибора при напряжении 220 В и токе 2 А?","options":["110 Вт","220 Вт","440 Вт","880 Вт"],"answer":"440 Вт","explanation":"P = UI = 220 × 2 = 440 Вт."},
    {"id":"phy-electric-10","subject":"physics","topic":"electricity","classes":[10,11],"difficulty":"advanced","text":"Два резистора 6 Ом и 3 Ом соединены параллельно. Чему равно их общее сопротивление?","options":["2 Ом","3 Ом","4 Ом","9 Ом"],"answer":"2 Ом","explanation":"1/R = 1/6 + 1/3 = 1/2, следовательно R = 2 Ом."},
    {"id":"phy-optics-8","subject":"physics","topic":"optics","classes":[8,8],"difficulty":"intermediate","text":"Чему равен угол отражения, если угол падения луча равен 35°?","options":["25°","35°","55°","70°"],"answer":"35°","explanation":"По закону отражения угол отражения равен углу падения."},
    {"id":"phy-optics-9","subject":"physics","topic":"optics","classes":[9,9],"difficulty":"advanced","text":"Изображение в плоском зеркале является…","options":["Действительным и перевёрнутым","Мнимым, прямым и равным предмету","Действительным и уменьшенным","Мнимым и перевёрнутым"],"answer":"Мнимым, прямым и равным предмету","explanation":"Плоское зеркало даёт мнимое, прямое изображение того же размера, на таком же расстоянии за зеркалом."},
    {"id":"phy-optics-10","subject":"physics","topic":"optics","classes":[10,11],"difficulty":"advanced","text":"Чему равно расстояние от тонкой линзы до изображения, если f = 10 см и предмет стоит в 15 см от неё?","options":["6 см","15 см","30 см","60 см"],"answer":"30 см","explanation":"1/f = 1/d + 1/b; 1/10 = 1/15 + 1/b, откуда 1/b = 1/30 и b = 30 см."},
    {"id":"phy-waves-9","subject":"physics","topic":"waves","classes":[9,9],"difficulty":"advanced","text":"Волна частотой 5 Гц распространяется со скоростью 20 м/с. Какова её длина?","options":["0,25 м","4 м","15 м","100 м"],"answer":"4 м","explanation":"Длина волны λ = v/f = 20/5 = 4 м."},
    {"id":"phy-waves-10","subject":"physics","topic":"waves","classes":[10,11],"difficulty":"advanced","text":"Какова частота электромагнитной волны длиной 3 м? Скорость света 3 × 10⁸ м/с.","options":["10⁷ Гц","10⁸ Гц","10⁹ Гц","9 × 10⁸ Гц"],"answer":"10⁸ Гц","explanation":"f = c/λ = 3 × 10⁸ / 3 = 10⁸ Гц."},
    {"id":"phy-modern-9","subject":"physics","topic":"modern","classes":[9,9],"difficulty":"advanced","text":"Из каких частиц состоит ядро атома?","options":["Протонов и нейтронов","Электронов и протонов","Только электронов","Фотонов и электронов"],"answer":"Протонов и нейтронов","explanation":"Атомное ядро состоит из положительно заряженных протонов и нейтральных нейтронов."},
    {"id":"phy-modern-10","subject":"physics","topic":"modern","classes":[10,11],"difficulty":"advanced","text":"Что показывает период полураспада радиоактивного вещества?","options":["Время уменьшения числа нераспавшихся ядер вдвое","Температуру начала распада","Массу одного атома","Скорость движения электронов"],"answer":"Время уменьшения числа нераспавшихся ядер вдвое","explanation":"Период полураспада — время, за которое распадается половина исходного числа радиоактивных ядер."},
    {"id":"m1-g1","subject":"math","topic":"arithmetic","classes":[1,1],"difficulty":"basic","text":"Сколько будет 3 + 4?","options":["6","7","8","9"],"answer":"7","explanation":"Если к 3 прибавить 4, получится 7."},
    {"id":"m1-g2","subject":"math","topic":"arithmetic","classes":[2,2],"difficulty":"basic","text":"Вычислите: 28 + 16.","options":["34","44","46","54"],"answer":"44","explanation":"28 + 10 = 38, затем 38 + 6 = 44."},
    {"id":"m1-g3","subject":"math","topic":"arithmetic","classes":[3,4],"difficulty":"basic","text":"Сколько будет 7 × 8?","options":["54","56","64","48"],"answer":"56","explanation":"7 умножить на 8 равно 56."},
    {"id":"m1-2","subject":"math","topic":"arithmetic","classes":[5,8],"difficulty":"intermediate","text":"Вычислите: 3 450 + 2 785 − 1 936.","options":["4 299","4 399","5 299","3 399"],"answer":"4 299","explanation":"3 450 + 2 785 = 6 235; 6 235 − 1 936 = 4 299."},
    {"id":"m1-3","subject":"math","topic":"arithmetic","classes":[9,11],"difficulty":"advanced","text":"Вычислите: 2³ × 5 − √81.","options":["31","71","49","40"],"answer":"31","explanation":"2³ × 5 − √81 = 8 × 5 − 9 = 31."},
    {"id":"m2-g1","subject":"math","topic":"arithmetic","classes":[1,1],"difficulty":"basic","text":"У Маши было 5 яблок. Ей дали ещё 2. Сколько яблок стало?","options":["6","7","8","3"],"answer":"7","explanation":"5 + 2 = 7 яблок."},
    {"id":"m2-g2","subject":"math","topic":"arithmetic","classes":[2,2],"difficulty":"basic","text":"Вычислите: 63 − 27.","options":["34","36","46","40"],"answer":"36","explanation":"63 − 20 = 43; 43 − 7 = 36."},
    {"id":"m2","subject":"math","topic":"arithmetic","classes":[3,4],"difficulty":"basic","text":"Вычислите: 325 + 148.","options":["463","473","483","4730"],"answer":"473","explanation":"325 + 148 = 473."},
    {"id":"m2-2","subject":"math","topic":"arithmetic","classes":[5,8],"difficulty":"intermediate","text":"Вычислите: 6 240 ÷ 12.","options":["420","520","502","5 200"],"answer":"520","explanation":"6 240 ÷ 12 = 520."},
    {"id":"m2-3","subject":"math","topic":"arithmetic","classes":[9,11],"difficulty":"advanced","text":"Упростите: 2(3² − 4) + 18 ÷ 3.","options":["16","22","26","34"],"answer":"16","explanation":"Сначала степень и скобки: 2(9−4)+6=10+6=16."},
    {"id":"m3","subject":"math","topic":"geometry","classes":[1,2,3,4],"difficulty":"basic","text":"Сколько сторон у пятиугольника?","options":["4","5","6","8"],"answer":"5","explanation":"У пятиугольника пять сторон."},
    {"id":"m3-2","subject":"math","topic":"geometry","classes":[5,8],"difficulty":"intermediate","text":"Найдите площадь прямоугольника со сторонами 12 см и 7 см.","options":["19 см²","38 см²","84 см²","168 см²"],"answer":"84 см²","explanation":"Площадь прямоугольника равна произведению сторон: 12 × 7 = 84 см²."},
    {"id":"m3-3","subject":"math","topic":"geometry","classes":[9,11],"difficulty":"advanced","text":"Найдите гипотенузу прямоугольного треугольника с катетами 9 см и 12 см.","options":["13 см","15 см","18 см","21 см"],"answer":"15 см","explanation":"По теореме Пифагора: c = √(9² + 12²) = √225 = 15 см."},
    {"id":"m4-g1","subject":"math","topic":"geometry","classes":[1,2],"difficulty":"basic","text":"На какую фигуру похож мяч?","options":["Круг","Квадрат","Треугольник","Прямоугольник"],"answer":"Круг","explanation":"На рисунке мяч имеет круглую форму."},
    {"id":"m4-g3","subject":"math","topic":"geometry","classes":[3,4],"difficulty":"basic","text":"Чему равен периметр прямоугольника со сторонами 3 см и 5 см?","options":["8 см","15 см","16 см","30 см"],"answer":"16 см","explanation":"Периметр равен 2 × (3 + 5) = 16 см."},
    {"id":"m5-g2","subject":"math","topic":"multiplication","classes":[2,2],"difficulty":"basic","text":"Сколько будет 2 × 3?","options":["5","6","8","9"],"answer":"6","explanation":"Два раза по три: 3 + 3 = 6."},
    {"id":"m5-g3","subject":"math","topic":"multiplication","classes":[3,4],"difficulty":"basic","text":"Чему равно 9 × 6?","options":["45","54","56","63"],"answer":"54","explanation":"9 × 6 = 54."},
    {"id":"m6-g1","subject":"math","topic":"word-problems","classes":[1,1],"difficulty":"basic","text":"На ветке сидели 4 птицы, 1 улетела. Сколько птиц осталось?","options":["3","4","5","2"],"answer":"3","explanation":"4 − 1 = 3 птицы."},
    {"id":"m6-g2","subject":"math","topic":"word-problems","classes":[2,2],"difficulty":"basic","text":"У Пети 3 ряда по 4 кубика. Сколько кубиков всего?","options":["7","12","16","10"],"answer":"12","explanation":"3 × 4 = 12 кубиков."},
    {"id":"m6-g3","subject":"math","topic":"word-problems","classes":[3,4],"difficulty":"basic","text":"В 4 коробках по 6 карандашей. Сколько карандашей всего?","options":["10","20","24","26"],"answer":"24","explanation":"4 × 6 = 24 карандаша."},
    {"id":"m7","subject":"math","topic":"fractions","classes":[4,4],"difficulty":"basic","text":"Какая дробь равна 1/2?","options":["2/3","3/6","4/5","1/3"],"answer":"3/6","explanation":"3/6 сокращается на 3 и равна 1/2."},
    {"id":"m7-2","subject":"math","topic":"fractions","classes":[5,8],"difficulty":"intermediate","text":"Вычислите: 3/4 + 5/8.","options":["1 1/8","1 3/8","8/12","7/8"],"answer":"1 3/8","explanation":"Приводим к общему знаменателю: 3/4 = 6/8; 6/8 + 5/8 = 11/8 = 1 3/8."},
    {"id":"m7-3","subject":"math","topic":"fractions","classes":[9,11],"difficulty":"advanced","text":"Решите уравнение: 2/3 x − 5 = 7.","options":["12","15","18","24"],"answer":"18","explanation":"2x/3 = 12, значит 2x = 36 и x = 18."},
    {"id":"m8","subject":"math","topic":"fractions","text":"Сколько составляет 25% от 80?","options":["10","20","25","40"],"answer":"20","explanation":"25% — это одна четверть; 80 ÷ 4 = 20."},
    {"id":"m9","subject":"math","topic":"equations","classes":[2,4],"difficulty":"basic","text":"Найдите x: x + 7 = 12.","options":["3","4","5","19"],"answer":"5","explanation":"x = 12 − 7 = 5."},
    {"id":"m9-2","subject":"math","topic":"equations","classes":[5,8],"difficulty":"intermediate","text":"Решите уравнение: 3x − 8 = 16.","options":["6","8","10","24"],"answer":"8","explanation":"3x = 24, поэтому x = 8."},
    {"id":"m9-3","subject":"math","topic":"equations","classes":[9,11],"difficulty":"advanced","text":"Решите уравнение: x² − 5x + 6 = 0.","options":["x = 2 или x = 3","x = −2 или x = −3","x = 1 или x = 6","x = 0 или x = 5"],"answer":"x = 2 или x = 3","explanation":"x² − 5x + 6 = (x − 2)(x − 3), откуда x = 2 или x = 3."},
    {"id":"m10","subject":"math","topic":"integers","text":"Вычислите: −3 + 8.","options":["−11","−5","5","11"],"answer":"5","explanation":"От −3 перемещаемся на 8 единиц вправо: получаем 5."},
    {"id":"m11","subject":"math","topic":"algebra","text":"Раскройте скобки: 3(x + 2).","options":["3x + 2","3x + 5","3x + 6","x + 6"],"answer":"3x + 6","explanation":"Умножаем каждое слагаемое в скобках на 3."},
    {"id":"m-algebra8","subject":"math","topic":"algebra","classes":[8,11],"difficulty":"intermediate","text":"Решите уравнение: 4x − 7 = 13.","options":["3","4","5","6"],"answer":"5","explanation":"4x = 20, поэтому x = 5."},
    {"id":"m-algebra9","subject":"math","topic":"algebra","classes":[8,11],"difficulty":"advanced","text":"Решите уравнение: x² − 5x + 6 = 0.","options":["x = 2 или x = 3","x = −2 или x = −3","x = 1 или x = 6","x = 0 или x = 5"],"answer":"x = 2 или x = 3","explanation":"Разложим на множители: (x − 2)(x − 3) = 0."},
    {"id":"m-geometry8","subject":"math","topic":"geometry","classes":[8,11],"difficulty":"intermediate","text":"Найдите площадь треугольника с основанием 10 см и высотой 6 см.","options":["16 см²","30 см²","60 см²","120 см²"],"answer":"30 см²","explanation":"Площадь треугольника равна основание × высота ÷ 2 = 30 см²."},
    {"id":"m-geometry9","subject":"math","topic":"geometry","classes":[8,11],"difficulty":"advanced","text":"Найдите гипотенузу прямоугольного треугольника с катетами 9 см и 12 см.","options":["13 см","15 см","18 см","21 см"],"answer":"15 см","explanation":"По теореме Пифагора: √(9² + 12²) = √225 = 15 см."},

    {"id":"m12","subject":"math","topic":"probability","text":"Какова вероятность выпадения орла при одном броске правильной монеты?","options":["0","1/4","1/2","1"],"answer":"1/2","explanation":"У монеты два равновероятных исхода, один из них — орёл."},
    {"id":"m13","subject":"math","topic":"advanced-math","text":"Чему равен квадратный корень из 81?","options":["8","9","18","27"],"answer":"9","explanation":"9 × 9 = 81, значит √81 = 9."},

    {"id":"r1-g1","subject":"russian","topic":"letters","classes":[1,1],"difficulty":"basic","text":"Какая буква первая в русском алфавите?","options":["А","Б","В","Я"],"answer":"А","explanation":"Русский алфавит начинается с буквы А."},
    {"id":"r1-g2","subject":"russian","topic":"letters","classes":[2,2],"difficulty":"basic","text":"Сколько слогов в слове «мама»?","options":["1","2","3","4"],"answer":"2","explanation":"В слове «мама» два гласных звука, значит два слога: ма-ма."},
    {"id":"r1-g3","subject":"russian","topic":"letters","classes":[3,4],"difficulty":"basic","text":"Сколько гласных букв в русском алфавите?","options":["6","10","12","21"],"answer":"10","explanation":"Гласных букв десять: а, е, ё, и, о, у, ы, э, ю, я."},
    {"id":"r1-2","subject":"russian","topic":"vocabulary","classes":[5,8],"difficulty":"intermediate","text":"Выберите точное значение слова «непринуждённый».","options":["Свободный, естественный","Очень поспешный","Совершенно случайный","Насильственный"],"answer":"Свободный, естественный","explanation":"«Непринуждённый» означает свободный, естественный, не скованный обстоятельствами."},
    {"id":"r1-3","subject":"russian","topic":"vocabulary","classes":[9,11],"difficulty":"advanced","text":"Какое средство выразительности использовано в выражении «море огней»?","options":["Метафора","Гипербола","Антитеза","Олицетворение"],"answer":"Метафора","explanation":"Метафора переносит значение по сходству: огни образно уподоблены морю."},
    {"id":"r2","subject":"russian","topic":"spelling","text":"Выберите проверочное слово к слову «леса́». ","options":["Лес","Лис","Леса","Лесной"],"answer":"Лес","explanation":"В слове «лес» гласная под ударением."},
    {"id":"r3","subject":"russian","topic":"parts-of-speech","classes":[2,4],"text":"Какой частью речи является слово «быстро»?","options":["Существительное","Глагол","Наречие","Прилагательное"],"answer":"Наречие","explanation":"Наречие отвечает на вопрос «как?» и обозначает признак действия."},
    {"id":"r3-2","subject":"russian","topic":"parts-of-speech","classes":[5,8],"difficulty":"intermediate","text":"Определите часть речи выделенного слова: «Мы остановились **около** дома». ","options":["Наречие","Предлог","Союз","Частица"],"answer":"Предлог","explanation":"«Около» связывает слова «остановились» и «дома», поэтому здесь это производный предлог."},
    {"id":"r3-3","subject":"russian","topic":"parts-of-speech","classes":[9,11],"difficulty":"advanced","text":"Определите часть речи слова «несмотря» в предложении: «Несмотря на усталость, туристы продолжали путь». ","options":["Деепричастие","Производный предлог","Союз","Наречие"],"answer":"Производный предлог","explanation":"«Несмотря на» здесь выражает уступку и управляет существительным «усталость», поэтому это производный предлог."},
    {"id":"r4-g1","subject":"russian","topic":"grammar","classes":[1,1],"difficulty":"basic","text":"На какой вопрос отвечает слово «бежит»?","options":["Что делает?","Какой?","Кто?","Где?"],"answer":"Что делает?","explanation":"Слово «бежит» называет действие и отвечает на вопрос «что делает?»."},
    {"id":"r4-g2","subject":"russian","topic":"grammar","classes":[2,2],"difficulty":"basic","text":"Какого рода слово «книга»?","options":["Мужского","Женского","Среднего","Общего"],"answer":"Женского","explanation":"Существительное «книга» — женского рода."},
    {"id":"r5","subject":"russian","topic":"sentence","text":"Какой знак поставить в конце вопроса?","options":["Точку","Запятую","Вопросительный знак","Тире"],"answer":"Вопросительный знак","explanation":"В конце вопросительного предложения ставится вопросительный знак."},
    {"id":"r6","subject":"russian","topic":"word-structure","text":"Какой корень в слове «лесной»?","options":["лес","ной","лесн","нойл"],"answer":"лес","explanation":"Однокоренные слова «лес», «лесной», «лесник» имеют общий корень «лес»."},
    {"id":"r7","subject":"russian","topic":"morphology","text":"Какой частью речи является слово «побежали»?","options":["Существительное","Прилагательное","Глагол","Наречие"],"answer":"Глагол","explanation":"«Побежали» обозначает действие и является глаголом прошедшего времени."},
    {"id":"r8","subject":"russian","topic":"syntax","text":"Какое предложение сложное?","options":["Наступило утро.","Солнце взошло, и птицы запели.","Яркий солнечный день.","Тихо."],"answer":"Солнце взошло, и птицы запели.","explanation":"В предложении две грамматические основы: солнце взошло; птицы запели."},
    {"id":"r9","subject":"russian","topic":"vocabulary","text":"Какое слово является синонимом слова «смелый»?","options":["Храбрый","Трусливый","Медленный","Тихий"],"answer":"Храбрый","explanation":"«Храбрый» и «смелый» близки по значению."},
    {"id":"r10","subject":"russian","topic":"text-analysis","text":"О чём говорит заголовок текста?","options":["О его теме или главной мысли","О числе предложений","О почерке автора","О размере страницы"],"answer":"О его теме или главной мысли","explanation":"Заголовок обычно называет тему текста или подсказывает его главную мысль."},

    {"id":"s1-g1","subject":"science","topic":"nature","classes":[1,1],"difficulty":"basic","text":"Что нужно цветку, чтобы он не завял?","options":["Вода","Шоколад","Игрушки","Соль"],"answer":"Вода","explanation":"Растениям нужна вода, чтобы жить и расти."},
    {"id":"s1","subject":"science","topic":"nature","classes":[2,2],"difficulty":"basic","text":"Что необходимо растениям для роста?","options":["Свет и вода","Только песок","Только ветер","Темнота"],"answer":"Свет и вода","explanation":"Для роста большинству растений нужны вода и свет."},
    {"id":"s1-3","subject":"science","topic":"nature","classes":[3,4],"difficulty":"basic","text":"Какая оболочка Земли включает воду океанов, рек и озёр?","options":["Атмосфера","Гидросфера","Литосфера","Биосфера"],"answer":"Гидросфера","explanation":"Водную оболочку Земли называют гидросферой."},
    {"id":"s1-3","subject":"science","topic":"nature","classes":[3,4],"text":"Какая оболочка Земли включает воду океанов, рек и озёр?","options":["Атмосфера","Гидросфера","Литосфера","Биосфера"],"answer":"Гидросфера","explanation":"Водную оболочку Земли называют гидросферой."},
    {"id":"s2","subject":"science","topic":"plants-animals","text":"К какой группе относится дуб?","options":["Грибы","Растения","Животные","Бактерии"],"answer":"Растения","explanation":"Дуб — многолетнее дерево, то есть растение."},
    {"id":"s3","subject":"science","topic":"human-health","text":"Что помогает сохранить здоровье зубов?","options":["Чистить зубы дважды в день","Есть только сладкое","Никогда не пить воду","Не чистить зубы"],"answer":"Чистить зубы дважды в день","explanation":"Регулярная чистка зубов помогает поддерживать их здоровье."},
    {"id":"s4","subject":"science","topic":"earth-space","text":"Как называется звезда, вокруг которой вращается Земля?","options":["Полярная звезда","Солнце","Сириус","Луна"],"answer":"Солнце","explanation":"Земля обращается вокруг Солнца."},
    {"id":"s5","subject":"science","topic":"seasons","text":"Какое явление часто наблюдается осенью у лиственных деревьев?","options":["Опадают листья","Появляются сосульки на листьях","Начинается цветение всех деревьев","Снег растёт на ветвях"],"answer":"Опадают листья","explanation":"Осенью многие лиственные деревья сбрасывают листья."},
    {"id":"s6","subject":"science","topic":"ecosystems","classes":[1,2],"text":"Кто является производителем пищи в большинстве наземных пищевых цепей?","options":["Зелёное растение","Волк","Гриб","Орёл"],"answer":"Зелёное растение","explanation":"Растения производят органические вещества, используя энергию света."},
    {"id":"s6-3","subject":"science","topic":"ecosystems","classes":[3,4],"text":"В цепи «трава → кузнечик → лягушка → цапля» кто является потребителем первого порядка?","options":["Трава","Кузнечик","Лягушка","Цапля"],"answer":"Кузнечик","explanation":"Кузнечик питается растением, поэтому он — потребитель первого порядка."},

    {"id":"e1","subject":"english","topic":"vocabulary","classes":[1,2,3,4],"difficulty":"basic","text":"Как переводится слово “apple”?","options":["Апельсин","Яблоко","Груша","Слива"],"answer":"Яблоко","explanation":"Apple — яблоко."},
    {"id":"e1-2","subject":"english","topic":"vocabulary","classes":[5,8],"difficulty":"intermediate","text":"Выберите перевод слова “careful”.","options":["Осторожный","Голодный","Скучающий","Сильный"],"answer":"Осторожный","explanation":"Careful переводится как «осторожный, внимательный»."},
    {"id":"e1-3","subject":"english","topic":"vocabulary","classes":[9,11],"difficulty":"advanced","text":"Выберите значение выражения “to take something for granted”.","options":["Считать что-то само собой разумеющимся","Взять что-то напрокат","Согласиться на предложение","Принять решение"],"answer":"Считать что-то само собой разумеющимся","explanation":"Take something for granted означает не ценить что-либо, считая его само собой разумеющимся."},
    {"id":"e2","subject":"english","topic":"grammar","classes":[2,4],"text":"Выберите правильную форму: She ___ a student.","options":["am","is","are","be"],"answer":"is","explanation":"С местоимением she в настоящем времени используется is."},
    {"id":"e2-2","subject":"english","topic":"grammar","classes":[5,8],"difficulty":"intermediate","text":"Выберите правильную форму: If it rains tomorrow, we ___ at home.","options":["stayed","will stay","stay yesterday","would stayed"],"answer":"will stay","explanation":"В условном предложении первого типа после if употребляется Present Simple, а в главной части — will + глагол."},
    {"id":"e2-3","subject":"english","topic":"grammar","classes":[9,11],"difficulty":"advanced","text":"Завершите условное предложение: If I had known about the meeting, I ___ there.","options":["will go","would have gone","went","would go"],"answer":"would have gone","explanation":"В третьем типе условных предложений используется if + Past Perfect и would have + третья форма глагола."},
    {"id":"e3","subject":"english","topic":"pronunciation","text":"С какой буквы начинается английский алфавит?","options":["A","B","C","Z"],"answer":"A","explanation":"Первая буква английского алфавита — A."},
    {"id":"e4","subject":"english","topic":"everyday-english","text":"Как по-английски вежливо спросить «Как тебя зовут?»","options":["How old are you?","What is your name?","Where are you?","How are you?"],"answer":"What is your name?","explanation":"What is your name? означает «Как тебя зовут?»."},
    {"id":"e5","subject":"english","topic":"reading","text":"Прочитайте: “Tom has a red ball.” Какого цвета мяч у Тома?","options":["Синий","Красный","Зелёный","Жёлтый"],"answer":"Красный","explanation":"В тексте сказано red ball — красный мяч."},
    {"id":"e6","subject":"english","topic":"verbs","text":"Выберите правильную форму: Yesterday we ___ to the park.","options":["go","goes","went","going"],"answer":"went","explanation":"Yesterday указывает на прошедшее время; прошедшая форма go — went."},

    {"id":"b1","subject":"biology","topic":"cells","classes":[5,6],"difficulty":"basic","text":"Какая структура управляет работой клетки и содержит наследственную информацию?","options":["Ядро","Клеточная стенка","Вакуоль","Цитоплазма"],"answer":"Ядро","explanation":"В ядре клетки находится основная часть наследственной информации; оно участвует в управлении клеткой."},
    {"id":"b1-3","subject":"biology","topic":"cells","classes":[7,8],"difficulty":"intermediate","text":"Какой органоид отвечает за клеточное дыхание и образование большей части АТФ?","options":["Митохондрия","Рибосома","Вакуоль","Комплекс Гольджи"],"answer":"Митохондрия","explanation":"В митохондриях происходит клеточное дыхание и образуется основная часть АТФ."},
    {"id":"b1-5","subject":"biology","topic":"cells","classes":[9,11],"difficulty":"advanced","text":"Какой процесс обеспечивает образование двух генетически идентичных дочерних клеток?","options":["Митоз","Мейоз","Оплодотворение","Транскрипция"],"answer":"Митоз","explanation":"При митозе одна клетка делится на две дочерние с одинаковым набором хромосом."},
    {"id":"b2","subject":"biology","topic":"plants","classes":[5,6],"difficulty":"basic","text":"В какой части растения обычно происходит фотосинтез?","options":["В зелёных листьях","Только в корнях","В семенах","Только в цветках"],"answer":"В зелёных листьях","explanation":"В зелёных клетках листьев находится хлорофилл, улавливающий энергию света."},
    {"id":"b2-3","subject":"biology","topic":"plants","classes":[7,8],"difficulty":"intermediate","text":"Какая ткань растения переносит воду и минеральные вещества от корней вверх?","options":["Ксилема","Флоэма","Покровная ткань","Механическая ткань"],"answer":"Ксилема","explanation":"Ксилема проводит воду и растворённые минеральные вещества от корней к надземным частям."},
    {"id":"b2-5","subject":"biology","topic":"plants","classes":[9,11],"difficulty":"advanced","text":"Какой конечный акцептор электронов используется в световой фазе фотосинтеза?","options":["НАДФ⁺","Кислород","Глюкоза","Углекислый газ"],"answer":"НАДФ⁺","explanation":"В световой фазе электроны передаются НАДФ⁺, который восстанавливается до НАДФ·Н."},
    {"id":"b3","subject":"biology","topic":"animals","classes":[5,6],"difficulty":"intermediate","text":"Какое животное относится к позвоночным?","options":["Дождевой червь","Медуза","Лягушка","Улитка"],"answer":"Лягушка","explanation":"Лягушка — земноводное позвоночное животное."},
    {"id":"b3-3","subject":"biology","topic":"animals","classes":[7,8],"difficulty":"intermediate","text":"Как называется орган дыхания большинства рыб?","options":["Жабры","Лёгкие","Трахеи","Кожа"],"answer":"Жабры","explanation":"Большинство рыб извлекает растворённый в воде кислород с помощью жабр."},
    {"id":"b3-5","subject":"biology","topic":"animals","classes":[9,11],"difficulty":"advanced","text":"Какой признак отличает членистоногих от кольчатых червей?","options":["Хитиновый наружный скелет и членистые конечности","Наличие двусторонней симметрии","Наличие нервной системы","Способность двигаться"],"answer":"Хитиновый наружный скелет и членистые конечности","explanation":"Для членистоногих характерны наружный хитиновый скелет и членистые конечности."},
    {"id":"b4","subject":"biology","topic":"human-body","classes":[8,8],"difficulty":"intermediate","text":"Какой орган перекачивает кровь по организму?","options":["Лёгкие","Сердце","Желудок","Печень"],"answer":"Сердце","explanation":"Сердце сокращается и обеспечивает движение крови по кровеносным сосудам."},
    {"id":"b4-5","subject":"biology","topic":"human-body","classes":[9,11],"difficulty":"advanced","text":"Как называется фаза сердечного цикла, во время которой желудочки сокращаются и выталкивают кровь в артерии?","options":["Систола","Диастола","Анафаза","Рефрактерный период"],"answer":"Систола","explanation":"Во время систолы желудочков кровь выбрасывается в аорту и лёгочный ствол."},
    {"id":"b5","subject":"biology","topic":"ecology","classes":[5,6],"difficulty":"basic","text":"Какое звено пищевой цепи получает энергию непосредственно от Солнца?","options":["Зелёное растение","Лиса","Гриб","Волк"],"answer":"Зелёное растение","explanation":"Растения используют солнечный свет для фотосинтеза и служат производителями пищи."},
    {"id":"b5-3","subject":"biology","topic":"ecology","classes":[7,8],"difficulty":"intermediate","text":"К какому трофическому уровню относится заяц в цепи «трава → заяц → лиса»?","options":["К производителям","К первичным потребителям","К вторичным потребителям","К редуцентам"],"answer":"К первичным потребителям","explanation":"Заяц питается растением-продуцентом, поэтому является первичным потребителем."},
    {"id":"b5-5","subject":"biology","topic":"ecology","classes":[9,11],"difficulty":"advanced","text":"Почему при переходе между трофическими уровнями обычно передаётся только малая часть энергии?","options":["Часть энергии расходуется на жизнедеятельность и рассеивается как тепло","Энергия полностью уничтожается хищниками","Производители перестают фотосинтезировать","Вся энергия накапливается в костях"],"answer":"Часть энергии расходуется на жизнедеятельность и рассеивается как тепло","explanation":"На каждом трофическом уровне значительная энергия используется организмами и рассеивается как тепло; дальше переходит лишь небольшая доля."},
    {"id":"b6","subject":"biology","topic":"genetics","classes":[9,9],"difficulty":"advanced","text":"Как называются участки ДНК, содержащие наследственную информацию о признаках?","options":["Гены","Органы","Клеточные стенки","Ферменты"],"answer":"Гены","explanation":"Гены — участки ДНК, несущие наследственную информацию."},
    {"id":"b6-2","subject":"biology","topic":"genetics","classes":[10,11],"difficulty":"advanced","text":"При скрещивании Aa × Aa какова вероятность рождения потомка с генотипом aa?","options":["0%","25%","50%","75%"],"answer":"25%","explanation":"Потомки могут иметь генотипы AA, Aa, Aa и aa; вероятность aa равна 1/4, или 25%."},
    {"id":"b7","subject":"biology","topic":"evolution","classes":[9,9],"difficulty":"advanced","text":"Как называется наследуемое свойство, которое помогает организму выживать в своей среде?","options":["Адаптация","Пищеварение","Дыхание","Испарение"],"answer":"Адаптация","explanation":"Адаптация — особенность организма, повышающая его приспособленность к условиям среды."},
    {"id":"b7-2","subject":"biology","topic":"evolution","classes":[10,11],"difficulty":"advanced","text":"Какая форма естественного отбора благоприятствует организмам обоих крайних вариантов признака?","options":["Движущий отбор","Стабилизирующий отбор","Разрывающий отбор","Искусственный отбор"],"answer":"Разрывающий отбор","explanation":"Разрывающий (дизруптивный) отбор поддерживает крайние варианты признака и действует против среднего значения."}
]


@app.get('/')
def index():
    return render_template('index.html')


@app.get('/api/subjects')
def subjects():
    raw_class = request.args.get('class')
    if raw_class is None:
        return jsonify(load_json('subjects.json'))
    try:
        school_class = int(raw_class)
    except (TypeError, ValueError):
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not 1 <= school_class <= 11:
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    return jsonify([subject for subject in load_json('subjects.json')
                    if school_class in subject.get('classes', list(range(1, 12)))])


@app.get('/api/topics')
def topics():
    subject = request.args.get('subject', '').strip()
    raw_class = request.args.get('class', '1')
    try:
        school_class = int(raw_class)
    except (TypeError, ValueError):
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not 1 <= school_class <= 11:
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not subject:
        return jsonify({'error': 'Не указан предмет'}), 400
    data = load_json('topics.json').get(subject)
    if data is None:
        return jsonify({'error': 'Предмет не найден', 'topics': []}), 404
    subject_data = next((s for s in load_json('subjects.json') if s['id'] == subject), {})
    if school_class not in subject_data.get('classes', list(range(1, 12))):
        return jsonify([])
    return jsonify([{**topic, 'subject': subject, 'class': school_class} for topic in data
                    if school_class in topic.get('classes', list(range(1, 12)))])


def question_difficulty(school_class):
    if school_class <= 4:
        return 'basic', 'Начальный'
    if school_class <= 8:
        return 'intermediate', 'Средний'
    return 'advanced', 'Продвинутый'


def school_level_hint(question):
    classes = question.get('classes', [])
    if classes:
        grade = classes[0]
        return 1 if grade <= 4 else 2 if grade <= 8 else 3
    topic = question.get('topic', '')
    if topic in {'advanced-math', 'algebra', 'sequences', 'powers-roots', 'genetics', 'evolution',
                 'stereometry', 'vectors', 'waves', 'modern'}:
        return 3
    if topic in {'fractions', 'integers', 'equations', 'probability', 'geometry', 'planimetry',
                 'areas', 'similarity', 'motion', 'forces', 'pressure', 'energy', 'thermal',
                 'electricity', 'optics'}:
        return 2
    return 1


def question_level(question):
    """Infer the school-programme level for each question."""
    explicit = question.get('difficulty')
    classes = question.get('classes') or []
    if classes:
        low, high = min(classes), max(classes)
        if low == high:
            return explicit or ('basic' if low <= 4 else 'intermediate' if low <= 8 else 'advanced')
        if high <= 4:
            return 'basic'
        if low >= 9:
            return 'advanced'
        if low >= 5 and high <= 8:
            return 'intermediate'
        if explicit:
            return explicit
    text = question.get('text', '').lower()
    topic = question.get('topic', '')
    subject = question.get('subject', '')
    if subject == 'math':
        if any(token in text for token in ('√', '²', '³', 'x²')) or topic in {'advanced-math', 'algebra'}:
            return 'advanced'
        if topic in {'equations', 'probability', 'fractions', 'integers'} or 'дроб' in text or 'процент' in text:
            return 'intermediate'
        return 'basic'
    if subject in {'science'}:
        return 'basic'
    if subject == 'biology':
        if topic in {'genetics', 'evolution'} or any(w in text for w in ('атф', 'митоз', 'трофическ', 'адаптац')):
            return 'advanced'
        if any(w in text for w in ('ксилем', 'позвоночн', 'жабр', 'пищев')):
            return 'intermediate'
        return 'basic'
    if subject == 'physics':
        if any(w in text for w in ('центрострем', 'полураспад', 'идеального газа', 'электромагнитной волны', 'тонкой линз')):
            return 'advanced'
        return 'intermediate' if topic not in {'modern', 'waves'} else 'advanced'
    if subject == 'russian':
        if any(w in text for w in ('метафор', 'сложное', 'синтаксис', 'деепричаст', 'несмотря')):
            return 'advanced'
        if any(w in text for w in ('нареч', 'предлог', 'корень', 'синоним', 'проверочное')):
            return 'intermediate'
        return 'basic'
    if subject == 'english':
        if any(w in text for w in ('third type', 'third conditional', 'third form', 'third-person')) or 'third' in text:
            return 'advanced'
        if any(w in text for w in ('if it rains', 'careful', 'yesterday', 'what is your name')):
            return 'intermediate'
        return 'basic'
    if topic in {'advanced-math', 'algebra', 'sequences', 'powers-roots', 'genetics', 'evolution',
                 'stereometry', 'vectors', 'waves', 'modern'}:
        return 'advanced'
    if topic in {'fractions', 'integers', 'equations', 'probability', 'geometry', 'planimetry',
                 'areas', 'similarity', 'motion', 'forces', 'pressure', 'energy', 'thermal',
                 'electricity', 'optics'}:
        return 'intermediate'
    return 'basic'


_generated_question_number = 0


def generate_arithmetic_practice(school_class, count=15):
    """Create fresh, grade-appropriate arithmetic items for another attempt."""
    global _generated_question_number
    generated = []
    for attempt in range(count):
        kind = attempt % 12
        options = None
        if school_class == 1:
            name = random.choice(('Аня', 'Ваня', 'Миша', 'Лена', 'Оля'))
            objects = random.choice(('яблок', 'карандашей', 'кубиков', 'наклеек', 'книг'))
            if kind == 0:
                a, b = random.randint(1, 8), random.randint(1, 9)
                answer, stem = a + b, f'Вычислите: {a} + {b}.'
            elif kind == 1:
                a, b = random.randint(2, 10), random.randint(1, 8)
                if b > a: a, b = b, a
                answer, stem = a - b, f'Вычислите: {a} − {b}.'
            elif kind == 2:
                a, answer = random.randint(1, 8), random.randint(2, 10)
                answer = max(a, answer); b = answer-a
                stem = f'Какое число нужно прибавить к {a}, чтобы получить {answer}?'
            elif kind == 3:
                a, b = random.randint(1, 5), random.randint(1, 5)
                answer = a+b; stem = f'У {name} {a} {objects}, ему дали ещё {b}. Сколько стало?'
            elif kind == 4:
                a, b = random.randint(3, 10), random.randint(1, 6)
                if b >= a: a=b+1
                answer = a-b; stem = f'На ветке сидели {a} птиц, {b} улетели. Сколько осталось?'
            elif kind == 5:
                a, answer = random.randint(2, 8), random.randint(3, 10)
                if a >= answer: a=answer-1
                stem = f'Продолжите счёт: {a}, {a+1}, __.'; answer=a+2
            elif kind == 6:
                a, b = random.randint(1, 8), random.randint(1, 8)
                answer=f'{a}+{b}'; stem=f'Какое выражение показывает {a} красных и {b} синих шаров вместе?'
                options=[answer,f'{a}-{b}',f'{b}-{a}',f'{a}+{b+1}']
            elif kind == 7:
                a=random.randint(1,8); answer=a; stem=f'Какое число стоит между {a-1} и {a+1}?'
            elif kind == 8:
                a=random.randint(1,6); b=random.randint(1,4); total=a+b; answer=total
                stem=f'У {name} было {total} {objects}. {a} отдали другу. Сколько осталось?'
                answer=total-a
            elif kind == 9:
                a,b=random.randint(1,6),random.randint(1,6)
                answer='Поровну' if a==b else 'Красных' if a>b else 'Зелёных'
                stem=f'В коробке {a} красных и {b} зелёных карандашей. Каких больше?'
                options=[answer,'Красных','Зелёных','Поровну']
            elif kind == 10:
                a=random.randint(1,8); b=random.randint(1,9-a); total=a+b; answer=b
                stem=f'У {name} было {total} шаров. {a} — красные. Сколько остальных?'
            else:
                answer=random.randint(1,10); a=random.randint(1,answer); b=answer-a
                stem=f'Какие два числа можно сложить, чтобы получить {answer}?'
                options=[f'{a} и {b}',f'{answer} и {answer}',f'{a} и {answer}',f'{b} и {answer+1}']
            if options is None or len(options)!=4:
                if isinstance(answer, int):
                    wrong = list(dict.fromkeys([answer+1, max(0,answer-1),answer+2,max(0,answer-2)]))[:3]
                    options=[str(answer)]+[str(n) for n in wrong]
                else:
                    options=[answer,'Другой вариант','Оба поровну','Недостаточно данных']
                while len(options)<4: options.append(str(answer+3+len(options)))
            random.shuffle(options)
            _generated_question_number += 1
            item = {'id':f'gen-math-{school_class}-{_generated_question_number}','subject':'math',
                    'topic':'arithmetic','classes':[1,1],'difficulty':'basic','text':stem,
                    'options':options,'answer':str(answer),'explanation':f'Правильный ответ: {answer}.'}
            QUESTIONS.append(item);generated.append(item)
            continue
        elif school_class == 2:
            kind2=attempt%6
            if kind2==0:
                a,b=random.randint(10,50),random.randint(1,49);answer=a+b;stem=f'Вычислите: {a}+{b}.'
            elif kind2==1:
                a,b=random.randint(20,90),random.randint(1,19);a=max(a,b);answer=a-b;stem=f'Вычислите: {a}−{b}.'
            elif kind2==2:
                a,b=random.randint(2,5),random.randint(2,5);answer=a*b;stem=f'Сколько будет {a} групп по {b}?'
            elif kind2==3:
                a,b=random.randint(2,5),random.randint(2,5);answer=b;stem=f'{a*b} предметов разделили поровну на {a} группы. Сколько в каждой?'
            elif kind2==4:
                answer=random.randint(1,100);a=random.randint(1,answer);stem=f'Какое число нужно прибавить к {a}, чтобы получить {answer}?';answer=answer-a
            else:
                a,b=random.randint(1,20),random.randint(1,20);answer=a+b;stem=f'У Маши {a} наклеек, у Оли {b}. Сколько всего?'
        elif school_class <= 4:
            kind3=attempt%6
            if kind3==0:
                a,b=random.randint(20,500),random.randint(10,250);answer=a+b;stem=f'Сложите {a} и {b}.'
            elif kind3==1:
                a,b=random.randint(20,500),random.randint(10,250);a=max(a,b);answer=a-b;stem=f'Вычислите разность {a} и {b}.'
            elif kind3==2:
                a,b=random.randint(2,9),random.randint(2,9);answer=a*b;stem=f'Сколько будет {a} × {b}?'
            elif kind3==3:
                b=random.randint(2,9);answer=random.randint(2,9);a=b*answer;stem=f'Разделите {a} на {b} поровну.'
            elif kind3==4:
                a,b=random.randint(2,8),random.randint(2,8);answer=a*b;stem=f'В {a} коробках лежат одинаковые наборы по {b} фломастеров. Сколько всего?'
            else:
                answer=random.randint(100,999);stem=f'Какое число получится, если округлить {answer} до десятков?';answer=round(answer,-1)
        elif school_class <= 8:
            kind4=attempt%6
            if kind4==0:
                a,b=random.randint(100,9999),random.randint(10,999);answer=a+b;stem=f'Найдите сумму {a} и {b}.'
            elif kind4==1:
                a,b=random.randint(100,9999),random.randint(10,999);a=max(a,b);answer=a-b;stem=f'Найдите разность {a} и {b}.'
            elif kind4==2:
                a,b=random.randint(12,99),random.randint(2,12);answer=a*b;stem=f'Вычислите произведение {a} и {b}.'
            elif kind4==3:
                b=random.randint(2,12);answer=random.randint(2,40);a=b*answer;stem=f'Разделите {a} на {b}.'
            elif kind4==4:
                speed,time=random.randint(20,80),random.randint(2,6);answer=speed*time;stem=f'Автобус ехал {time} часа со скоростью {speed} км/ч. Найдите путь.'
            else:
                a,b=random.randint(10,90),random.randint(2,9);answer=a*b;stem=f'Сколько рублей стоят {a} предметов по {b} рублей каждый?'
        else:
            operator = random.choice(['+', '−', '×', '÷'])
            if operator == '÷':
                b = random.randint(3, 20)
                answer = random.randint(10, 99)
                a = b * answer
            elif operator == '×':
                a, b = random.randint(25, 999), random.randint(11, 99)
                answer = a * b
            else:
                a, b = random.randint(1000, 99999), random.randint(100, 9999)
                if operator == '−' and a < b:
                    a, b = b, a
                answer = a + b if operator == '+' else a - b
            stem = f'Вычислите: {a} {operator} {b}.'
        _generated_question_number += 1
        wrong = {answer + 1, answer - 1, answer + 10, max(0, answer - 10)} - {answer}
        options = [str(answer)] + [str(n) for n in wrong]
        while len(options) < 4:
            options.append(str(answer + 20 + len(options)))
        random.shuffle(options)
        item = {
            'id': f'gen-math-{school_class}-{_generated_question_number}',
            'subject': 'math', 'topic': 'arithmetic',
            'classes': [school_class, school_class], 'difficulty': question_difficulty(school_class)[0],
            'text': stem, 'options': options[:4],
            'answer': str(answer), 'explanation': f'Правильный ответ: {answer}.'
        }
        QUESTIONS.append(item)
        generated.append(item)
    return generated


def generate_topic_practice(subject, topic, school_class, count=15):
    """Create varied question versions for a subject/topic/class attempt."""
    global _generated_question_number
    if subject == 'math':
        return generate_math_topic_practice(topic, school_class, count)

    pool = [q for q in QUESTIONS
            if q['subject'] == subject and q['topic'] == topic
            and not q['id'].startswith('gen-')
            and question_matches_class(q, school_class)]
    if not pool:
        pool = [q for q in QUESTIONS if q['subject'] == subject and q['topic'] == topic]
    if not pool:
        return []
    prompt_frames = ('{question}', 'Выберите правильный ответ. {question}',
                     'Проверьте знания по теме: {question}',
                     'Найдите верный вариант ответа. {question}',
                     'Ответьте, опираясь на изученное: {question}',
                     'Мини-задание: {question}')
    generated = []
    random.shuffle(pool)
    for attempt in range(count):
        source = pool[attempt % len(pool)]
        _generated_question_number += 1
        item = dict(source)
        item['id'] = f"gen-{subject}-{topic}-{school_class}-{_generated_question_number}"
        item['text'] = prompt_frames[attempt % len(prompt_frames)].format(question=source['text'])
        item['classes'] = [school_class, school_class]
        item['difficulty'] = question_difficulty(school_class)[0]
        item['options'] = list(source['options'])
        random.shuffle(item['options'])
        generated.append(item)
    QUESTIONS.extend(generated)
    return generated


def generate_math_topic_practice(topic, school_class, count=15):
    """Build varied, grade-level problems for common mathematics topics."""
    global _generated_question_number
    if topic == 'arithmetic':
        return generate_arithmetic_practice(school_class, count)
    generated = []
    level = question_difficulty(school_class)[0]
    templates = []
    if topic == 'fractions':
        if school_class <= 4:
            templates = [('Чему равна половина числа {even}?', lambda even: str(even//2)),
                         ('Чему равна четверть числа {four}?', lambda four: str(four//4)),
                         ('Сколько половинок в целом яблоке?', lambda: '2'),
                         ('Какая доля больше: половина или четверть?', lambda: 'Половина')]
        elif school_class <= 8:
            templates = [('Какую часть составляет {a} из {b}?', lambda a,b: f'{a}/{b}'),
                         ('Сложите {a}/{d} и {c}/{d}. Укажите числитель суммы.', lambda a,c: str(a+c)),
                         ('Найдите {p}% от {hundred}.', lambda p,hundred: str(p*hundred//100)),
                         ('Сократите дробь {double}/{den}. Укажите числитель.', lambda double,den: str(double//2))]
        else:
            templates = [('Решите: {a}x/{den} = {rhs}.', lambda a,den,rhs: str(rhs*den//a)),
                         ('Найдите {p}% от {hundred}.', lambda p,hundred: str(p*hundred//100)),
                         ('Сложите {a}/{d} + {c}/{d}; укажите числитель.', lambda a,c: str(a+c)),
                         ('Какова обратная величина числа {a}/{b}?', lambda a,b: f'{b}/{a}')]
    elif topic in ('equations','algebra'):
        if school_class <= 4:
            templates = [('Найдите пропущенное число: □ + {a} = {total}.', lambda a,total: str(total-a)),
                         ('Найдите пропущенное число: □ − {a} = {b}.', lambda a,b: str(a+b)),
                         ('У {a} было несколько яблок, дали ещё {b}, стало {total}. Сколько дали?', lambda a,b,total: str(total-a)),
                         ('Какое число больше {a} на {b}?', lambda a,b: str(a+b))]
        elif school_class <= 8:
            templates = [('Решите: {a}x = {product}.', lambda a,product: str(product//a)),
                         ('Найдите x: x + {a} = {total}.', lambda a,total: str(total-a)),
                         ('Решите: {a}x + {b} = {rhs}.', lambda a,b,rhs: str((rhs-b)//a)),
                         ('Найдите x: {a}x − {b} = {rhs}.', lambda a,b,rhs: str((rhs+b)//a))]
        else:
            templates = [('Решите: x² − {sum}x + {product}=0. Укажите меньший корень.', lambda r1: str(r1)),
                         ('Решите: {a}x = {product}.', lambda a,product: str(product//a)),
                         ('Для функции y={a}x+{b} найдите y при x={x}.', lambda a,b,x: str(a*x+b)),
                         ('Найдите производную f(x)={a}x²+{b}x.', lambda a,b,x: f'{2*a}x+{b}')]
    elif topic in ('geometry','planimetry','areas'):
        if school_class <= 2:
            templates = [('Сколько углов у треугольника?', lambda: '3'),
                         ('Сколько сторон у квадрата?', lambda: '4'),
                         ('Какая фигура круглая?', lambda: 'Круг'),
                         ('Сколько вершин у прямоугольника?', lambda: '4')]
        elif school_class <= 4:
            templates = [('Найдите периметр прямоугольника со сторонами {a} и {b} см.',lambda a,b:str(2*(a+b))),
                         ('Найдите площадь прямоугольника {a} × {b} см.',lambda a,b:str(a*b)),
                         ('У квадрата сторона {a} см. Найдите периметр.',lambda a:str(4*a)),
                         ('У фигуры стороны {a},{b},{c},{d} см. Найдите периметр.',lambda a,b,c,d:str(a+b+c+d))]
        elif school_class <= 8:
            templates = [('Найдите площадь прямоугольника со сторонами {a} и {b} см.',lambda a,b:str(a*b)),
                         ('Найдите площадь треугольника с основанием {a} и высотой {b} см.',lambda a,b:str(a*b//2)),
                         ('Чему равна сумма углов четырёхугольника?',lambda:str(360)),
                         ('У параллелограмма основание {a} см и высота {b} см. Найдите площадь.',lambda a,b:str(a*b))]
        else:
            templates = [('Найдите площадь круга радиусом {a}. Ответ без π.',lambda a:str(a*a)),
                         ('Чему равен квадрат гипотенузы с катетами {a} и {b}?',lambda a,b:str(a*a+b*b)),
                         ('Найдите объём параллелепипеда с рёбрами {a},{b},2.',lambda a,b:str(2*a*b)),
                         ('Найдите скалярное произведение ({a};1)·({b};1).',lambda a,b:str(a*b+1))]
    elif topic == 'multiplication': templates = [
        ('Сколько будет {a} × {b}?',lambda a,b:str(a*b)),
        ('Разделите {product} на {a}.',lambda a,b:str(b)),
        ('В {a} рядах по {b} мест. Сколько мест всего?',lambda a,b:str(a*b)),
        ('Какое число умножили на {a}, если получили {product}?',lambda a,b:str(b))]
    elif topic == 'word-problems': templates = [
        ('У Лены {a} книг и {b} журналов. Сколько всего предметов?',lambda a,b:str(a+b)),
        ('В магазине купили {a} тетрадей по {b} рублей. Сколько заплатили?',lambda a,b:str(a*b)),
        ('Автобус ехал {b} часов со скоростью {a} км/ч. Найдите путь.',lambda a,b:str(a*b)),
        ('Было {product} яблок. {a} съели. Сколько осталось?',lambda a,b:str(a*b-a))]
    elif topic == 'integers': templates = [
        ('Вычислите ({neg}) + {pos}.',lambda neg,pos:str(pos-neg)),
        ('Вычислите {pos} − (−{neg}).',lambda neg,pos:str(pos+neg)),
        ('Утром было −{neg}°C, потеплело на {pos}°C. Какова температура?',lambda neg,pos:str(pos-neg))]
    elif topic == 'probability': templates = [
        ('В коробке {a} красных и {b} синих фишек. Сколько всего?',lambda a,b:str(a+b)),
        ('Какова вероятность орла при одном броске честной монеты?',lambda:'1/2'),
        ('На кубике сколько чётных исходов?',lambda:'3'),
        ('Из {total} карточек {a} красные. Какова вероятность взять красную?',lambda a,total:f'{a}/{total}')]
    generated=[]
    for template_index in range(count):
        _generated_question_number += 1
        if templates:
            template,calculate=templates[template_index%len(templates)]
            a,b=random.randint(2,12),random.randint(2,12);c=random.randint(1,9);p=random.choice((10,20,25,50));x=random.randint(1,9)
            template_vars={'a':a,'b':b,'c':c,'d':12,'p':p,'x':x,'product':a*b,
                           'sum':a+b,'total':a+b,'neg':a,'pos':b,'even':2*a,
                           'four':4*a,'hundred':4*a,'double':2*a,'den':4*a,
                           'rhs':a*b+b,'r1':min(a,b),'other':max(a,b),
                           'r2':a*b,'pvalue':p}
            needed=inspect.signature(calculate).parameters
            answer=str(calculate(**{name:template_vars[name] for name in needed}))
            text=template.format(**template_vars)
            try:
                numeric_answer=int(answer)
                wrong=[str(numeric_answer+1),str(numeric_answer-1),str(numeric_answer+2)]
            except ValueError:
                wrong=['1/3','1/4','3/4']
            options=[answer]+wrong
            random.shuffle(options)
            generated.append({'id':f'gen-math-{school_class}-{_generated_question_number}','subject':'math','topic':topic,'classes':[school_class,school_class],'difficulty':level,'text':text,'options':options,'answer':answer,'explanation':f'Правильный ответ: {answer}.'})
            continue
        if topic == 'fractions':
            if school_class <= 4:
                whole = random.randrange(2, 10, 2)
                answer, text = whole // 2, f'Чему равна половина числа {whole}?'
            elif school_class <= 8:
                denominator = random.choice([4, 5, 6, 8, 10])
                n1, n2 = random.randint(1, denominator - 1), random.randint(1, denominator - 1)
                answer, text = n1 + n2, f'Сложите дроби {n1}/{denominator} + {n2}/{denominator}. Укажите числитель суммы.'
            else:
                answer = random.randint(3, 15); a = random.randint(2, 9); b = random.randint(1, 8)
                text = f'Найдите x: {a}x/{a + 1} = {a * answer}/{a + 1}.'
        elif topic in {'equations', 'algebra'}:
            if school_class <= 4:
                answer = random.randint(2, 20); addend = random.randint(1, answer)
                text = f'Найдите пропущенное число: □ + {addend} = {answer + addend}.'
            elif school_class <= 8:
                answer = random.randint(2, 20); a = random.randint(2, 9); b = random.randint(1, 15)
                text = f'Решите уравнение: {a}x + {b} = {a * answer + b}.'
            else:
                answer = random.randint(2, 12); other = random.randint(2, 12)
                text = f'Решите уравнение: x² − {answer + other}x + {answer * other} = 0. Укажите меньший корень.'
                answer = min(answer, other)
        elif topic in {'geometry', 'planimetry', 'areas'}:
            if school_class <= 2:
                sides = random.choice([3, 4, 5, 6]); answer = sides
                text = f'Сколько сторон у фигуры с {sides} сторонами?'
            elif school_class <= 4:
                a, b = random.randint(2, 9), random.randint(2, 9)
                answer, text = a * b, f'Найдите площадь прямоугольника со сторонами {a} и {b} см.'
            elif school_class <= 8:
                base, height = random.randrange(4, 22, 2), random.randint(3, 12)
                answer, text = base * height // 2, f'Найдите площадь треугольника с основанием {base} см и высотой {height} см.'
            else:
                a, b = random.randint(3, 12), random.randint(4, 15)
                answer, text = a * a + b * b, f'Чему равен квадрат гипотенузы прямоугольного треугольника с катетами {a} и {b}?'
        elif topic == 'integers':
            a, b = random.randint(-20, 20), random.randint(-20, 20)
            answer, text = a + b, f'Вычислите сумму целых чисел ({a}) и ({b}).'
        elif topic == 'multiplication':
            if school_class <= 2:
                a, b = random.randint(2, 5), random.randint(2, 5)
            else:
                a, b = random.randint(2, 12), random.randint(2, 12)
            answer = a * b if random.choice((True, False)) else a
            if answer == a:
                text = f'Вычислите: {a * b} ÷ {b}.'
            else:
                text = random.choice((f'Сколько будет {a} × {b}?',
                                      f'В {a} коробках по {b} карандашей. Сколько карандашей всего?'))
        elif topic == 'word-problems':
            if school_class <= 2:
                a, b = random.randint(2, 8), random.randint(1, 9)
                if random.choice((True, False)):
                    answer, text = a + b, f'В корзине {a} груш и {b} яблок. Сколько фруктов в корзине?'
                else:
                    total = a + b
                    answer, text = b, f'Было {total} наклеек. {a} уже подарили. Сколько наклеек подарили потом?'
            elif school_class <= 4:
                unit = random.randint(3, 12); count = random.randint(2, 9)
                answer = unit * count
                text = random.choice((f'За {count} одинаковых билетов по {unit} рублей заплатили сколько?',
                                      f'В {count} пакетах по {unit} печений. Сколько печений всего?',
                                      f'Велосипедист проезжает {unit} км за час. Сколько он проедет за {count} часов?'))
            else:
                speed, time = random.randint(20, 80), random.randint(2, 6)
                answer = speed * time
                text = f'Поезд ехал {time} ч со скоростью {speed} км/ч. Какое расстояние он прошёл?'
        elif topic in {'probability'}:
            if school_class <= 4:
                red, blue = random.randint(1, 5), random.randint(1, 5)
                answer, text = red + blue, f'В коробке {red} красных и {blue} синих фишек. Сколько фишек всего?'
            else:
                total = random.randint(6, 12); favorable = random.randint(1, total - 1)
                answer, text = f'{favorable}/{total}', f'В мешке {favorable} красных шаров из {total}. Какова вероятность достать красный шар?'
        elif topic in {'planimetry', 'areas', 'similarity', 'stereometry', 'vectors'}:
            if school_class <= 8:
                a, b = random.randint(3, 12), random.randint(3, 12)
                answer, text = a * b, f'Найдите площадь прямоугольника со сторонами {a} см и {b} см.'
            elif topic == 'stereometry':
                radius, height = random.randint(2, 8), random.randint(2, 10)
                answer, text = radius * radius * height, f'Чему равен объём цилиндра радиусом {radius} и высотой {height} (без множителя π)?'
            elif topic == 'vectors':
                a, b = random.randint(2, 8), random.randint(2, 8)
                answer, text = a * a + b * b, f'Найдите квадрат длины вектора ({a}; {b}).'
            else:
                a, b = random.randint(3, 12), random.randint(4, 15)
                answer, text = a * b, f'Найдите произведение сторон подобных фигур при коэффициенте {a} и длине стороны {b}.'
        else:
            return []
        distractors = []
        for delta in (1, -1, 2, -2, 3, -3, 5):
            candidate = answer + delta if isinstance(answer, int) else None
            if candidate is not None and candidate != answer and candidate not in distractors:
                distractors.append(candidate)
            if len(distractors) == 3:
                break
        if len(distractors) < 3:
            distractors = [f'{answer} (другой ответ)', f'{answer} (ошибка)', f'{answer} (проверка)']
        answer_text = str(answer)
        options = [answer_text] + [str(x) for x in distractors[:3]]
        random.shuffle(options)
        q = {'id': f'gen-math-{school_class}-{_generated_question_number}', 'subject': 'math',
             'topic': topic, 'classes': [school_class, school_class], 'difficulty': level,
             'text': text, 'options': options, 'answer': answer_text,
             'explanation': f'Правильный ответ: {answer_text}.'}
        QUESTIONS.append(q)
        generated.append(q)
    return generated


def question_matches_class(question, school_class):

    """Only serve questions at or below the level appropriate for this grade."""
    classes = question.get('classes')
    if classes:
        if len(classes) == 2 and classes[0] != classes[1]:
            if not classes[0] <= school_class <= classes[1]:
                return False
        elif school_class not in classes:
            return False
    level_rank = {'basic': 0, 'intermediate': 1, 'advanced': 2}
    grade_rank = 0 if school_class <= 4 else 1 if school_class <= 8 else 2
    # Easier questions may serve as revision, but higher-grade material must
    # never appear in a younger class's quiz.
    return level_rank[question_level(question)] <= grade_rank


@app.get('/api/quiz')
def quiz():
    """Return a randomized practice set for a subject or topic."""
    subject, topic = request.args.get('subject'), request.args.get('topic')
    try:
        limit = min(max(int(request.args.get('limit', 15)), 1), 15)
    except (TypeError, ValueError):
        return jsonify({'error': 'limit должен быть числом от 1 до 15'}), 400
    try:
        school_class = int(request.args.get('class', '1'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    if not 1 <= school_class <= 11:
        return jsonify({'error': 'Класс должен быть числом от 1 до 11'}), 400
    valid_subjects = {s['id']: s for s in load_json('subjects.json')}
    if subject and subject not in valid_subjects:
        return jsonify({'error': 'Предмет не найден', 'questions': []}), 404
    if subject and school_class not in valid_subjects[subject].get('classes', list(range(1, 12))):
        return jsonify({'error': 'Этот предмет недоступен для выбранного класса', 'questions': []}), 404
    if subject == 'math' and school_class >= 8 and topic != 'arithmetic':
        return jsonify({'error': 'С 8 класса выберите алгебру или геометрию', 'questions': []}), 404
    # Topic is optional: omitting it returns a mixed practice set across the subject.
    if topic:
        topic_data = load_json('topics.json').get(subject or '', [])
        topic_entry = next((t for t in topic_data if t['id'] == topic), None)
        if topic_entry is None:
            return jsonify({'error': 'Тема не найдена', 'questions': []}), 404
        if school_class not in topic_entry.get('classes', list(range(1, 12))):
            return jsonify({'error': 'Эта тема недоступна для выбранного класса', 'questions': []}), 404
    difficulty, difficulty_label = question_difficulty(school_class)
    if subject and topic:
        generate_topic_practice(subject, topic, school_class, count=15)
    # Extend the starter bank with authored questions expanded into individual
    # grade records and a reproducible bank of level-appropriate variants.
    extra_questions = list(authored_questions()) + list(numeric_questions())
    known_ids = {q['id'] for q in QUESTIONS}
    QUESTIONS.extend(q for q in extra_questions if q['id'] not in known_ids)
    # Use only age-appropriate questions; a chosen topic gets its own set.
    eligible = [q for q in QUESTIONS
                if question_matches_class(q, school_class)
                and (question_level(q) == difficulty
                     or {'basic': 0, 'intermediate': 1, 'advanced': 2}[question_level(q)]
                        <= {'basic': 0, 'intermediate': 1, 'advanced': 2}[difficulty])]
    if topic:
        if school_class not in topic_entry.get('classes', list(range(1, 12))):
            return jsonify({'error': 'Эта тема недоступна для выбранного класса', 'questions': []}), 404
        topic_items = [q for q in eligible
                       if q['subject'] == subject and q['topic'] == topic]
        # If this topic has no authored question for the selected grade yet,
        # use the nearest lower-grade revision item instead of raising an error.
        if not topic_items:
            topic_items = [q for q in QUESTIONS
                           if q['subject'] == subject and q['topic'] == topic
                           and min(q.get('classes') or [1]) <= school_class]
        items = [q for q in topic_items if question_level(q) == difficulty]
        # If the topic's questions have not yet been authored for this level,
        # provide its closest earlier lesson for review, never a harder one.
        if not items:
            rank = {'basic': 0, 'intermediate': 1, 'advanced': 2}
            topic_bank = [q for q in QUESTIONS
                          if q['subject'] == subject and q['topic'] == topic
                          and rank[question_level(q)] <= rank[difficulty]]
            if topic_bank:
                best_level = max(rank[question_level(q)] for q in topic_bank)
                items = [q for q in topic_bank if rank[question_level(q)] == best_level]
                difficulty_label = f'{difficulty_label} · повторение более ранней темы'

    else:
        topic_items = [q for q in eligible if not subject or q['subject'] == subject]
        items = [q for q in topic_items if question_level(q) == difficulty]
        if not items and topic_items:
            items = topic_items
            difficulty_label = f'{difficulty_label} · повторение доступных тем'
    # Items are selected through the grade-aware eligible bank above; the
    # fallback is intentionally an earlier-grade revision item.
    items = [q for q in items if question_matches_class(q, school_class)
             or (topic and min(q.get('classes') or [1]) <= school_class)]
    if any(question_level(q) != difficulty for q in items) and len(items) > 0:
        difficulty_label = f'{difficulty_label} · подборка по уровню класса'

    # Let the browser avoid questions used in its previous attempts. If the
    # whole bank was already seen, start a fresh cycle instead of returning an
    # empty test. Shuffle answer choices too, so a repeat cycle is not identical.
    excluded_ids = {item for item in request.args.get('exclude', '').split(',') if item}
    fresh_items = [q for q in items if q['id'] not in excluded_ids]
    if fresh_items:
        items = fresh_items
    # Never make a focused practice session longer than 15 questions.
    question_cap = min(limit, 15)
    random.shuffle(items)
    response = []
    for question in items[:question_cap]:
        public_question = {k: v for k, v in question.items()
                           if k not in ('answer', 'explanation', 'classes', 'difficulty')}
        public_question['options'] = list(public_question['options'])
        random.shuffle(public_question['options'])
        public_question.update({'difficulty_label': difficulty_label, 'class': school_class,
                                'question_level': question_level(question)})
        response.append(public_question)
    if not response and subject and topic:
        preview = [q for q in QUESTIONS if q['subject'] == subject and q['topic'] == topic]
        if preview:
            safe_preview = [q for q in preview if question_matches_class(q, school_class)] or preview
            nearest = min(safe_preview, key=lambda q: abs(
                {'basic': 0, 'intermediate': 1, 'advanced': 2}[question_level(q)]
                - {'basic': 0, 'intermediate': 1, 'advanced': 2}[difficulty]))
            response = [{**{k: v for k, v in nearest.items() if k not in ('answer', 'explanation', 'classes', 'difficulty')},
                         'difficulty_label': f'{difficulty_label} · повторение темы', 'class': school_class,
                         'question_level': difficulty}]
    return jsonify(response)


@app.post('/api/check')
def check():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get('answers'), list):
        return jsonify({'error': 'Ожидается JSON с массивом answers'}), 400
    results = []
    score = 0
    for item in payload['answers']:
        if not isinstance(item, dict):
            continue
        q = next((q for q in QUESTIONS if q['id'] == item.get('question_id')), None)
        if not q:
            continue
        correct = item.get('answer') == q['answer']
        score += int(correct)
        results.append({'question_id': q['id'], 'correct': correct,
                        'correct_answer': q['answer'], 'explanation': q['explanation']})
    return jsonify({'score': score, 'total': len(results), 'results': results})


if __name__ == '__main__':
    app.run(debug=True)
