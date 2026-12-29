# F-35B stol maketi, 1:48

F-35B samolyotining taglikda turadigan 3D maketi. Uzunligi 325 mm, qanot yoyilmasi 222 mm.

![Maketning to'rt tomondan ko'rinishi](images/model.png)

Maket qurolsiz va harbiy belgilarsiz. Dvigatel, ventilyator, soplo va sensorlar ishlamaydigan yaxlit shakllar. Ventilyator lyuki, shassi va uning eshiklari harakatlanadi.

## Papkalar

| Papka | Ichida |
|---|---|
| `project/` | Modelning o'zi: qismlar, yig'ma va Try it sahnasi |
| `blender/` | Tayyor Blender fayli, GLB nusxasi va ularni yaratadigan skript |
| `generator/` | Modelni yaratadigan Python skriptlari |
| `viewer/` | Modelni rasmga oladigan skript |
| `kvark/` | Samolyotdan kvarkkacha kattalashtiradigan sahifa |
| `images/` | Tayyor rasm |
| `reference/` | Suratlar va o'lchamlar manbalari |
| `archive/v1/` | Suratlarga moslanishidan oldingi birinchi versiya |

`project/` ichidagi `.stl.txt` fayllar base64 ko'rinishidagi oddiy STL. Birini ochish uchun:

```bash
base64 -d project/airframe_body.stl.txt > orqa_yarmi.stl
```

## Blender

![Uchish yo'lagida, shassi tushirilgan](images/blender-runway.png)

![Havoda, shassi va ventilyator lyuki ochiq](images/blender-gear.png)

`blender/f35b.blend` Blender 4.5 LTS da yaratilgan, 4.2 da ham ochiladi (yangiroq faylligi haqida ogohlantiradi). Boshqa dasturlar uchun `f35b.glb` (shassi yig'ilgan) va `f35b_gear_down.glb` (shassi tushirilgan) bor.

O'lchami haqiqiy: 1 birlik = 1 metr, uzunligi 15,6 m, burni -Y tomonda. Faylda ikkita sahna bor, ular oynaning yuqori o'ng burchagida tanlanadi:

- `Runway`: samolyot uchish yo'lagida, shassisi tushirilgan. Kameralar: `Cam_Runway`, `Cam_Gear`.
- `Flight`: bulutlar ustida, lyuk va shassi ochilib yopiladi. Kameralar: `Cam_Turntable`, `Cam_Closeup`, `Cam_Below`, `Cam_Rear`.

Boshqarish uchun `F35B_Control` ni (`Runway` da `RW_F35B_Control`) tanlab, Object Properties > Custom Properties ni oching:

| Sozlama | Vazifasi |
|---|---|
| `gear_down` | Shassi: 0 yig'ilgan, 1 tushirilgan. Eshiklari o'zi ochilib yopiladi |
| `fan_door_deg` | Ventilyator lyuki: 0 yopiq, 68 ochiq |
| `wheel_turn_deg` | G'ildiraklarni aylantiradi |

`Flight` da dastlabki ikkitasi animatsiyaga ulangan. Qo'lda o'zgartirish uchun sozlama ustida o'ng tugmani bosib, Clear Keyframes ni tanlang. Har bir sahna 240 kadr, 24 fps.

G'ildiraklar oralig'i e'lon qilingan F-35A o'lchamiga mos (bazasi 6,0 m, izi 4,3 m). G'ildirak o'lchami, oyoqlar va eshiklar fotolardan chamalangan, yig'ilish harakati soddalashtirilgan. UV yoyilmasi yo'q. Fayl Cycles bilan tekshirilgan, EEVEE sinalmagan.

Qayta yaratish uchun 3D Builds buyrug'ining `--built` eksporti, `bpy` 4.5 va `manifold3d` kerak:

```bash
F35_GEAR=1 python generator/export.py
```

```bash
python blender/make_blend.py built.json blender
```

Birinchi buyruq shassi bo'linmalarining choklari bor nusxani `out/project-gear/` ga yozadi, `built.json` o'sha papkadan eksport qilinadi.

## Animatsiya

`video/f35b-animatsiya.mp4`: 28 soniya, 1920×1080, 30 fps. Uchish, shassini tushirish, qo'nish va ventilyator lyukini ochish. Ovozi sintez qilingan. Qayta yaratish uchun Playwright, ffmpeg va `viewer/` ichida `npm install` kerak:

```bash
node video/render.cjs kadrlar
```

```bash
python3 video/sound.py ovoz.wav
```

```bash
ffmpeg -framerate 30 -i kadrlar/%05d.jpg -i ovoz.wav -af loudnorm=I=-15:TP=-1.5 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -ar 48000 -shortest video.mp4
```

## Vertikal video

`short/f35b-short.mp4`: 45 soniya, 1080×1920, o'zbekcha diktor va subtitr. Ventilyatorning nega kerakligini tushuntiradi. Ssenariy va manbalar `short/reja.json` da, sahna `short/sahna.js` da. Dvigatel, val, mufta va soplo burilishi soddalashtirilgan illyustratsiya. Umumiy render dvigateli (`dvigatel.js`) repozitoriyga qo'yilmagan.

## Samolyotdan kvarkkacha

`kvark/` ichidagi sahifa modelning haqiqiy o'lchamidan boshlab bitta nuqtaga uzluksiz yaqinlashadi: qoplama, uglerod tolalari, grafit qatlamlari, atom, yadro, proton va kvark. Ko'rish uchun:

```bash
python3 -m http.server 8000 --directory kvark
```

Keyin brauzerda `http://localhost:8000` ni oching. `kvark/make_mesh.py` sahifaning yengil modelini `blender/f35b.glb` dan yaratadi. Atomdan kichik bosqichlarda rang va shakllar shartli, o'lchamlar haqiqiy.

## Chop etish

![Bo'laklar](images/pieces.png)

Korpus uy printeri uchun sakkiz bo'lakka ajratilgan: old va orqa yarmi, ikkita qanot, ikkita gorizontal dum va ikkita vertikal dum. Eng kattasi 98 × 42 × 164 mm. Hammasi 180 × 180 mm stolga sig'adi.

- **Yig'ish:** korpus yarimlarini ikkita bosma kalit, qanot va dumlarni 14 mm uzunlikdagi 14 ta 1 mm sim to'g'rilaydi. Hammasi yelimlanadi.
- **Tayanch:** faqat shassi bo'linmalarining ichida kerak. Qanot va dumlar tik turgani uchun ularga brim qo'shing.
- **Yupqa joylar:** qanot va dumlarning orqa cheti oxirgi 2–5 mm da 0,8 mm dan yupqa. Sim teshiklari tor chiqsa, 1 mm parma bilan oching.
- Taglik, shassi, eshiklar va mayda qismlar smola yoki SLS uchun belgilangan.

Bo'laklar hali chop etib ko'rilmagan, yelimlangan joylarning mustahkamligi sinalmagan.

## Modelni qayta yaratish

```bash
pip install -r generator/requirements.txt
```

```bash
python3 generator/export.py
```

Buyruq `project/` ichidagi shakllarni qaytadan yozadi va lyuk korpusga tegmasligini tekshiradi. Boshqa papkaga yozish uchun `F35_OUT` o'zgaruvchisini bering. `generator/try_gear.py` Try it sahnalariga shassini qo'shadi.

## Shassi

| Sozlama | Vazifasi |
|---|---|
| `shassi` | Uchala oyoq: 0 tushirilgan, 90 yig'ilgan |
| `shassi_eshiklari` | To'rtta eshik: 0 yopiq, 92 ochiq |

Avval eshiklarni oching, keyin oyoqlarni yig'ing, oxirida eshiklarni yoping. Tartib buzilsa, qismlar bir-birining ichidan o'tib ketadi.

Chop etishda har bir oyoq 1 mm zanglamas sim ustida buriladi: bitta 22 mm va ikkita 16 mm. Eshiklar yopiq yoki ochiq holatda yelimlanadi, ularning qalinligi taxminan 1 mm.

Tezkor rasm olish uchun `viewer/` ichida `npm install` ni ishga tushiring, Playwright va Chromium ham kerak. Keyin `python3 generator/body.py` korpus rasmini `out/` ichiga saqlaydi.

## Aniqlik chegarasi

- Asosiy konturlar suratlardan o'lchangan, ular orasidagi korpus kesimlari taxminiy.
- Choklar naqshi soddalashtirilgan, haqiqiysining aynan nusxasi emas.
- Lyukning 68° burchagi fotodan ko'z bilan chamalangan.
- Shassi soddalashtirilgan: oyoqlar bitta o'qda buriladi, g'ildiraklar aylanmaydi. O'lchamlari fotolardan chamalangan.
- Maketni taglikda saqlang: shassi g'ildiraklarda turishga sinalmagan va tushgan holatda qulflanmaydi.
- Taglikning mustahkamligi va devorlarning chop etishga yaroqliligi sinalmagan.
