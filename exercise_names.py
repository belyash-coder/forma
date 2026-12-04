"""Russian terminology used to build exercise titles from catalog movements."""
import re
from functools import lru_cache


def words(value):
    return " ".join(re.findall(r"[^\W_]+", value.casefold().replace("ё", "е")))


# Movement stems combine with equipment and position modifiers below.
MOVEMENTS = dict(line.split("|", 1) for line in """
floor ez bar press|Жим EZ-грифа лёжа на полу
incline plank hold|Удержание планки с руками на возвышении
overhead triceps stretch|Растяжка трицепса с рукой над головой
single leg extension|Разгибание одной ноги
single leg press|Жим одной ногой
trx hamstring curl|Сгибание ног в петлях TRX
wall hamstring stretch|Растяжка задней поверхности бедра у стены
wall push ups|Отжимания от стены
90 90 hold|Удержание позиции 90/90
90 90 switch|Смена позиции 90/90
ab rollout|Выкатывание на пресс
ab wheel rollout|Выкатывание с роликом для пресса
air bike|Аэробайк
ankle stretch|Растяжка голеностопа
adductor stretch|Растяжка приводящих мышц бедра
archer pull ups|Подтягивания «лучник»
archer push ups|Отжимания «лучник»
arnold press|Жим Арнольда
assisted pull ups|Подтягивания с поддержкой
assisted dips|Отжимания на брусьях с поддержкой
back extension|Гиперэкстензия
back lever|Задний вис
back squat|Приседания со штангой на спине
ball pike|Подъём таза с ногами на фитболе
pull apart|Разведение рук перед собой
pull through|Тяга между ног
shoulder external rotation|Внешнее вращение плеча
calf stretch|Растяжка икроножных мышц
chest stretch|Растяжка грудных мышц
clamshell|Ракушка
clamshells|Ракушка
clamshell hold|Удержание «ракушки»
figure 4 stretch|Растяжка в позиции «четвёрка»
figure 4 glute stretch|Растяжка ягодичных в позиции «четвёрка»
fire hydrant|Отведение бедра в упоре на четвереньках
glute bridge|Ягодичный мостик
glute bridge hold|Удержание ягодичного мостика
good morning|Наклоны «доброе утро»
hamstring stretch|Растяжка задней поверхности бедра
hip thrust|Подъём таза с опорой спиной
hip thrust hold|Удержание подъёма таза с опорой спиной
it band stretch|Растяжка подвздошно-большеберцового тракта
lat stretch|Растяжка широчайших мышц спины
lateral walk|Боковые шаги
overhead press|Жим над головой
pallof press|Жим Паллофа
rear delt stretch|Растяжка задней дельты
romanian deadlift|Румынская тяга
hip abduction|Отведение бедра
hip abduction hold|Удержание отведённого бедра
hip adduction|Приведение бедра
hip adduction hold|Удержание приведённого бедра
shoulder stretch|Растяжка плеча
squat|Приседания
squat hold|Удержание в приседе
squat pulse|Пружинящие приседания
leg curl|Сгибание ног
row|Тяга к корпусу
sumo walk|Шаги в широком полуприседе
terminal knee extension|Разгибание колена в конечной амплитуде
triceps stretch|Растяжка трицепса
box squat|Приседания на тумбу
bulgarian split squat|Болгарские сплит-приседания
calf raise|Подъём на носки
calf raise hold|Удержание на носках
curl|Сгибание рук на бицепс
front raise|Подъём рук перед собой
isometric squat hold|Изометрическое удержание приседа
lunge|Выпады
overhead extension|Разгибание рук над головой
preacher curl|Сгибание рук на скамье Скотта
preacher hammer curl|Молотковые сгибания на скамье Скотта
pullover|Пуловер
rear delt row|Тяга на задние дельты
reverse lunge|Выпады назад
bent over row|Тяга в наклоне
wrist curl|Сгибание кистей
zercher hold|Удержание веса в сгибах локтей (Зерхер)
zercher squat hold|Удержание приседа Зерхера
battle rope double slam|Двойной удар тренировочными канатами
battle ropes|Волны тренировочными канатами
bear crawl|Медвежья проходка
bear plank hold|Удержание медвежьей планки
behind the back barbell shrug|Шраги со штангой за спиной
behind the neck lat pulldown|Тяга верхнего блока за голову
behind the neck press|Жим из-за головы
behind the neck pull up|Подтягивания за голову
bulgarian split stretch|Растяжка в болгарском выпаде
child s pose|Поза ребёнка
couch stretch|Растяжка сгибателей бедра с опорой
decline plank hold|Удержание планки с ногами на возвышении
dips|Отжимания на брусьях
bench dips|Обратные отжимания от скамьи
hollow hold|Удержание положения «лодочка» на спине
leg pull in|Подтягивание коленей к груди
bench press|Жим лёжа
bench pull|Тяга лёжа с опорой грудью на скамью
bent arm pullover|Пуловер с согнутыми руками
bent arm barbell pullover|Пуловер со штангой с согнутыми руками
bent arm ez bar pullover|Пуловер с EZ-грифом с согнутыми руками
bent knee copenhagen raises|Подъём таза в копенгагенской планке с согнутой ногой
bicep curl|Сгибание рук на бицепс
bicycle crunch|Скручивания «велосипед»
bird dog|Разноимённое разгибание руки и ноги на четвереньках
bird dog hold|Удержание разноимённых руки и ноги на четвереньках
boat pose|Поза лодки
lateral raise|Подъём рук через стороны
bow pose|Поза лука
box jump|Запрыгивания на тумбу
burpees|Бёрпи
butterfly stretch|Растяжка «бабочка»
chest press|Жим от груди
crunch|Скручивания
crunches|Скручивания
external rotation|Внешнее вращение плеча
fly|Разведение рук на грудные
hammer curl|Молотковые сгибания рук
glute kickback|Отведение ноги назад
glute kickback hold|Удержание ноги в отведении назад
overhead tricep extension|Разгибание рук на трицепс над головой
reverse fly|Обратные разведения рук
tricep kickback|Разгибание руки на трицепс в наклоне
tricep pushdown|Разгибание рук на трицепс вниз
upright row|Тяга к подбородку
camel pose|Поза верблюда
captain s chair knee raise|Подъём коленей в упоре на локтях
captain s chair leg raise|Подъём ног в упоре на локтях
cat cow|Кошка-корова
cat stretch|Растяжка спины «кошка»
chair pose|Поза стула
cheat curl|Сгибание рук с читингом
chest fly|Сведения рук на грудные
shrug|Шраги
chin tuck hold|Удержание подбородка втянутым
chin ups|Подтягивания обратным хватом
clap push ups|Отжимания с хлопком
clean|Взятие на грудь
clean and jerk|Взятие на грудь и толчок
incline bench press|Жим лёжа на наклонной скамье
lat pulldown|Тяга верхнего блока
pull up|Подтягивания
pull ups|Подтягивания
push up|Отжимания
push ups|Отжимания
leg press|Жим ногами
cobra stretch|Поза кобры
cocoons|Складка лёжа с подтягиванием коленей
commando pull up|Подтягивания «коммандо»
concentration curl|Концентрированное сгибание руки
copenhagen plank|Копенгагенская планка
copenhagen plank raises|Подъём таза в копенгагенской планке
cossack squat|Казачьи приседания
cow face pose|Поза коровьей головы
crab dips|Отжимания в обратном упоре
crescent lunge|Высокий выпад (поза полумесяца)
cross body crunch|Диагональные скручивания
cross body hammer curl|Молотковые сгибания к противоположному плечу
cross body shoulder stretch|Растяжка плеча рукой поперёк груди
crow pose|Поза ворона
cycling|Езда на велосипеде
dancer pose|Поза танцора
goblet squat|Кубковые приседания
kickstand deadlift|Становая тяга с опорой носком задней ноги
overhead carry|Ходьба с весом над головой
reverse curl|Сгибание рук обратным хватом
reverse wrist curl|Разгибание кистей
skull crusher|Французский жим лёжа
somersault squat|Приседания с весом между ног за пятками
step up to balance|Зашагивание на тумбу с удержанием равновесия
sumo squat|Приседания сумо
svend press|Жим Свенда
dead bug|Мёртвый жук
dead bug hold|Удержание «мёртвый жук»
dead hang|Вис на перекладине
deadlift|Становая тяга
deep squat hold|Удержание глубокого приседа
diamond push ups|Алмазные отжимания
chest dips|Отжимания на брусьях с акцентом на грудь
dolphin pose|Поза дельфина
donkey calf raise|Подъём на носки «ослик»
doorway chest stretch|Растяжка грудных в дверном проёме
clean and press|Взятие на грудь и жим
dead clean|Взятие на грудь с пола
dead split snatch|Рывок с пола с уходом в ножницы
jerk|Толчок
push press|Жимовой швунг
split jerk|Толчок в ножницы
swing snatch|Рывок из замаха
downward facing dog|Собака мордой вниз
downward dog knee tuck|Собака мордой вниз с подтягиванием колена
downward dog pedal|Поочерёдное опускание пяток в собаке мордой вниз
downward dog to knee drive|Переход из собаки мордой вниз с выносом колена
downward dog to low lunge|Переход из собаки мордой вниз в низкий выпад
downward dog to plank|Переход из собаки мордой вниз в планку
downward dog to upward dog|Переход из собаки мордой вниз в собаку мордой вверх
drag curl|Сгибание рук с отведением локтей назад
dragon flag|Флаг дракона
curl and press|Сгибание рук и жим над головой
face pull|Тяга к лицу
farmer s walk|Прогулка фермера
floor press|Жим лёжа на полу
front squat|Фронтальные приседания
pistol squat|Приседания «пистолетик»
shoulder press|Жим на плечи
side bend|Боковые наклоны
snatch|Рывок
split squat|Сплит-приседания
tricep extension|Разгибание рук на трицепс
triceps extension|Разгибание рук на трицепс
windmill|Мельница
windmills|Мельница
eagle pose|Поза орла
easy pose|Простая поза со скрещёнными ногами
elliptical trainer|Эллиптический тренажёр
extended side angle pose|Поза вытянутого бокового угла
reverse grip row|Тяга к корпусу обратным хватом
spider curl|Сгибание рук «паук»
fish pose|Поза рыбы
flexed arm hang|Вис на согнутых руках
floor kettlebell pullover|Пуловер с гирей лёжа на полу
flutter kicks|Поочерёдные махи ногами лёжа («ножницы»)
frog stretch|Растяжка «лягушка»
front lever|Передний вис
garland pose|Поза гирлянды
hack squat|Гакк-приседания
hack squat calf raise|Подъём на носки в гакк-тренажёре
half kneeling hip flexor rock|Динамическая растяжка сгибателей бедра с опорой на колено
half moon pose|Поза полумесяца
handstand hold|Удержание стойки на руках
handstand push ups|Отжимания в стойке на руках
hang clean|Взятие на грудь с виса
hang power clean|Взятие на грудь с виса в полуприсед
hang snatch|Рывок с виса
hanging knee raise|Подъём коленей в висе
hanging l sit|Уголок в висе
hanging leg raise|Подъём ног в висе
hanging pike|Подъём прямых ног к перекладине из виса
hanging tuck hold|Удержание виса с коленями у груди
happy baby pose|Поза счастливого ребёнка
head to knee pose|Поза «голова к колену»
heel elevated squat|Приседания с приподнятыми пятками
heel flicks|Бег с захлёстом голени
heel to toe walk|Ходьба с пятки на носок по линии
heel touches|Касания пяток лёжа
hero pose|Поза героя
hex bar deadlift|Становая тяга с трэп-грифом
high foot leg press|Жим ногами с высокой постановкой стоп
high knees|Бег с высоким подниманием коленей
high plank|Планка на прямых руках
hollow body hold|Удержание положения «лодочка» на спине
horizontal leg press|Горизонтальный жим ногами
human flag|Флаг на опоре
hyperextension bench hold|Удержание корпуса на скамье для гиперэкстензии
inchworm|Проходка руками «гусеница»
incline dumbbell press|Жим гантелей на наклонной скамье
incline treadmill walk|Ходьба на беговой дорожке с наклоном
inverted row|Горизонтальные подтягивания
isometric neck lateral flexion|Изометрический наклон шеи в сторону
isometric split squat|Удержание нижней позиции сплит-приседа
jackknife sit up|Складка на пресс
jefferson curl|Наклон Джефферсона
jump rope|Прыжки со скакалкой
jump squat|Приседания с выпрыгиванием
jumping jacks|Прыжки «джампинг-джек»
bottoms up hold|Удержание гири дном вверх
bottoms up press|Жим гири дном вверх
close grip floor press|Жим лёжа на полу узким хватом
curl iso hold|Изометрическое удержание сгибания рук
goblet lunge|Выпады с весом у груди
halo|Вращение веса вокруг головы
lunge press|Выпад с жимом вверх
offset reverse lunge and press|Выпад назад и жим с весом на одной стороне
overhead hold|Удержание веса над головой
rack hold|Удержание веса у плеча
rotational lunge|Выпад с поворотом корпуса
russian twist|Русские скручивания
sumo deadlift|Становая тяга сумо
sumo high pull|Тяга сумо к подбородку
swing|Махи
swing clean|Взятие на грудь из замаха
tibialis raise|Подъём носков (передняя большеберцовая)
turkish get ups|Турецкий подъём
knee push ups|Отжимания с коленей
knee to chest stretch|Растяжка с подтягиванием колена к груди
hip flexor stretch|Растяжка сгибателей бедра
wrist stretch|Растяжка запястий
l sit|Уголок
landmine press|Жим штанги в упоре
landmine single arm overhead hold|Удержание штанги в упоре одной рукой над головой
lateral leg swing|Махи ногой в сторону
lean back 90 90 hold|Удержание позиции 90/90 с отклонением назад
leg extension|Разгибание ног
front to back leg swing|Махи ногой вперёд и назад
legs up the wall pose|Поза «ноги у стены»
lizard stretch|Поза ящерицы
locust pose|Поза саранчи
low lunge|Низкий выпад
low lunge to half split|Переход из низкого выпада в полушпагат
leg raise|Подъём ног
quad stretch|Растяжка передней поверхности бедра
medicine ball side throw|Боковой бросок медбола
medicine ball slam|Бросок медбола в пол
mountain climbers|Скалолаз
mountain pose|Поза горы
muscle snatch|Силовой рывок без подседа
muscle ups|Выход силой
muscle up|Выход силой
neck side stretch|Боковая растяжка шеи
negative pull ups|Негативные подтягивания
neutral grip pull ups|Подтягивания нейтральным хватом
nordic hamstring curl|Нордические сгибания ног
floor glute bridge press|Жим лёжа на полу в ягодичном мостике
overhead squat|Приседания с весом над головой
pec deck|Сведение рук в тренажёре «бабочка»
pendlay row|Тяга Пендли
pigeon stretch|Поза голубя
pike push ups|Отжимания уголком
pilates kneeling side kick|Мах ногой в сторону из упора на колено (пилатес)
pilates leg pull back|Подъём ноги в обратном упоре (пилатес)
pilates leg pull front|Подъём ноги в переднем упоре (пилатес)
pilates roll down|Скручивание позвоночника вниз (пилатес)
pilates roll over|Перекат с ногами за голову (пилатес)
pilates saw|Пила (пилатес)
pilates side bend|Боковой наклон в упоре (пилатес)
pilates spine stretch forward|Вытяжение позвоночника вперёд (пилатес)
pilates spine twist|Повороты корпуса сидя (пилатес)
planche|Горизонтальный упор «планш»
planche lean|Наклон вперёд в упоре на руках
plank|Планка
plank knee tuck|Планка с подтягиванием коленей
glute drive|Подъём таза в тренажёре
seated dip machine|Жим вниз сидя в тренажёре на трицепс
plate pinch|Удержание блинов щипковым хватом
plow pose|Поза плуга
plyo lunge|Выпады со сменой ног в прыжке
plyo push up|Плиометрические отжимания
pseudo planche push ups|Отжимания с наклоном в псевдопланш
puppy pose|Поза щенка
push jerk|Толчковый швунг
pyramid pose|Поза пирамиды
rack pull|Становая тяга с упоров
rear delt fly|Разведение рук на задние дельты
reclined butterfly|Бабочка лёжа
renegade row|Тяга гантели в планке
reverse crunches|Обратные скручивания
reverse grip bent over row|Тяга в наклоне обратным хватом
reverse nordic curl|Обратные нордические сгибания
reverse plank|Обратная планка
reverse plank dips|Опускание таза из обратной планки
reverse tabletop hip pulses|Пружинящие подъёмы таза в обратном упоре
reverse tabletop hold|Удержание обратного упора
revolved chair pose|Поза стула со скручиванием
revolved crescent lunge|Высокий выпад со скручиванием
support hold|Удержание упора на прямых руках
rope climb|Лазание по канату
rowing machine|Гребной тренажёр
running|Бег
sandbag carry|Ходьба с мешком
corpse pose|Шавасана
scapular pull ups|Лопаточные подтягивания
scissor kicks|Горизонтальные «ножницы» ногами
forward fold|Наклон вперёд
forward fold to half lift|Переход из наклона вперёд в полуподъём
spinal twist|Скручивание позвоночника
straddle stretch|Растяжка с широко разведёнными ногами
shrimp squat|Приседания «креветка»
side lunge|Боковые выпады
side plank|Боковая планка
side plank with leg lift|Боковая планка с подъёмом ноги
side plank leg lift hold|Удержание боковой планки с поднятой ногой
lateral raise machine|Подъём рук через стороны в тренажёре
rdl hold|Удержание положения румынской тяги
sissy squat|Сисси-приседания
sit ups|Подъёмы корпуса лёжа
six inch hold|Удержание прямых ног над полом
skierg|Лыжный тренажёр
sled push|Толкание саней
sled row|Тяга саней к себе
sphinx pose|Поза сфинкса
spiderman push up|Отжимания «человек-паук»
spoto press|Жим Спото
hip bridge|Подъём таза лёжа
knee tuck|Подтягивание коленей
push up hands on ball|Отжимания с руками на мяче
wall squat|Приседания у стены
stair climber|Тренажёр-лестница
side bend flow|Динамические наклоны в стороны
standing split|Шпагат стоя
stationary bike|Велотренажёр
step ups|Зашагивания на тумбу
stiff leg deadlift|Становая тяга на прямых ногах
straight arm pulldown|Тяга верхнего блока прямыми руками
straight bar dips|Отжимания на прямой перекладине
strict curl|Строгие сгибания рук
suitcase carry|Ходьба с весом в одной руке («чемодан»)
superman|Супермен
supine windshield wipers|Опускание ног в стороны лёжа («дворники»)
supported shoulderstand|Стойка на плечах с поддержкой
single leg stand|Стойка на одной ноге
t bar row|Тяга Т-грифа
tandem stance|Стойка с пяткой к носку
thoracic bridge|Поворот грудного отдела из опоры («грудной мост»)
thread the needle|Продевание руки под корпусом («нитка в иголку»)
thread the needle flow|Динамическое продевание руки под корпусом
three legged downward dog|Собака мордой вниз с поднятой ногой
thruster|Трастер (приседание с жимом)
toes to bar|Подъём носков к перекладине
torso twists|Повороты корпуса
treadmill running|Бег на беговой дорожке
tree pose|Поза дерева
triangle pose|Поза треугольника
triceps dip hold on dip bars|Удержание в отжиманиях на брусьях
triceps dip hold on bench|Удержание в обратных отжиманиях от скамьи
y fly|Y-разведения рук
upward facing dog|Собака мордой вверх
v sit|Удержание V-уголка
v ups|V-складка на пресс
walking|Ходьба
walking lunge|Выпады в ходьбе
wall ball|Броски медбола в стену из приседа
wall sit|Стульчик у стены
warrior i|Поза воина I
warrior ii|Поза воина II
warrior iii|Поза воина III
weighted dips|Отжимания на брусьях с отягощением
weighted pull up|Подтягивания с отягощением
weighted wall crunch|Скручивания у стены с отягощением
wide legged forward fold|Наклон вперёд с широко расставленными ногами
world s greatest stretch|Комплексная растяжка из выпада с поворотом корпуса
wrist roller|Наматывание груза на ролик для запястий
zercher squat|Приседания Зерхера
zottman curl|Сгибания Зоттмана
stand|Удержание стойки
step up|Зашагивание на тумбу
""".strip().splitlines())

MODIFIERS = dict(line.split("|", 1) for line in """
single arm|одной рукой
one arm|одной рукой
single leg|на одной ноге
wide grip|широким хватом
close grip|узким хватом
wide stance|с широкой постановкой ног
close stance|с узкой постановкой ног
reverse grip|обратным хватом
chest supported|с опорой грудью
straight bar cable|на блоке с прямой рукоятью
balance dome|на балансировочной полусфере
stability ball|на фитболе
smith machine|в тренажёре Смита
plate loaded|в тренажёре с дисковой нагрузкой
double kettlebell|с двумя гирями
double dumbbell|с двумя гантелями
single dumbbell|с одной гантелью
barbell|со штангой
dumbbell|с гантелями
kettlebell|с гирей
ez bar|с EZ-грифом
machine|в тренажёре
cable|на блоке
banded|с резиновой лентой
band|с резиновой лентой
bodyweight|с собственным весом
trx|в петлях TRX
ring|на гимнастических кольцах
rings|на гимнастических кольцах
bench|с опорой на скамью
plate|с блином
v bar|с V-образной рукоятью
bent over|в наклоне
side lying|лёжа на боку
incline|на наклонной опоре
decline|с обратным наклоном
deficit|с возвышения
seated|сидя
standing|стоя
kneeling|с коленей
lying|лёжа
floor|на полу
supine|лёжа на спине
pause|с паузой
paused|с паузой
supported|с опорой
bilateral|двумя руками
""".strip().splitlines())


def _movement(key):
    if key in MOVEMENTS:
        return MOVEMENTS[key], []
    for prefix in MODIFIERS:
        ending = key.removeprefix(prefix + " ")
        if ending != key and (parsed := _movement(ending)):
            title, modifiers = parsed
            return title, [*modifiers, MODIFIERS[prefix]]
    return None


@lru_cache(maxsize=2048)
def russian_exercise_name(name):
    match = _movement(words(name))
    return " ".join([match[0], *match[1]]) if match else name
