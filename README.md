run service 
```
source lab8/bin/activate
cd lab88
python manage.py runserver 0.0.0.0:8000
```
now, requests from go-back will complete correctly
tg - @vsc05

*example of correct scenario 
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
January 18, 2026 - 18:16:23
Django version 4.2.4, using settings 'lab88.settings'
Starting development server at http://0.0.0.0:8000/
Quit the server with CONTROL-C.

🚀 Запуск асинхронных расчетов для BID: 76
[18/Jan/2026 18:17:00] "POST /calculate_bid/ HTTP/1.1" 202 100
BID 76, CalcID 171: Power=1364
✅ Расчеты завершены для BID 76. Отправка колбэка.
✅ Колбэк успешно отправлен на Go-сервер. Статус: 200
```

*example of bad scenario
```
(lab8) a1233@LADA-Priora-4 lab88 % python manage.py runserver 0.0.0.0:3000
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
January 18, 2026 - 18:12:13
Django version 4.2.4, using settings 'lab88.settings'
Starting development server at http://0.0.0.0:3000/
Quit the server with CONTROL-C.

[18/Jan/2026 18:12:30] code 400, message Bad request version ('\x9f¥\x06\x83J\x96ëRä·à')
[18/Jan/2026 18:12:30] You're accessing the development server over HTTPS, but it only supports HTTP.
[18/Jan/2026 18:12:30] code 400, message Bad request version ('m;_\x01eúVmúå§f8\x14È\x83\x96\x14¬!|wîNòF\x84Ø\x00*')
```

*django-back used only for calculating and it work ONLY with my go-back, it have a secret. that compares in every usage of django-back
