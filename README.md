# F-35B stol maketi, 1:48

F-35B samolyotining taglikda turadigan 3D maketi. Uzunligi 325 mm, qanot yoyilmasi 222 mm.

![Maketning to'rt tomondan ko'rinishi](images/model.png)

Maket qurolsiz va harbiy belgilarsiz. Dvigatel, ventilyator, soplo va sensorlar ishlamaydigan yaxlit shakllar. Harakatlanadigan yagona qismi ventilyator lyuki.

## Papkalar

| Papka | Ichida |
|---|---|
| `project/` | Modelning o'zi: qismlar, yig'ma va Try it sahnasi |
| `blender/` | Tayyor Blender fayli, GLB nusxasi va ularni yaratadigan skript |
| `generator/` | Modelni yaratadigan Python skriptlari |
| `viewer/` | Modelni rasmga oladigan skript |
| `images/` | Tayyor rasm |
| `reference/` | Suratlar va o'lchamlar manbalari |
| `archive/v1/` | Suratlarga moslanishidan oldingi birinchi versiya |

`project/` ichidagi `.stl.txt` fayllar base64 ko'rinishidagi oddiy STL. Birini ochish uchun:

```bash
base64 -d project/body.stl.txt > body.stl
```

## Blender

![Blender'da olingan kadr](images/blender.png)

`blender/f35b.blend` Blender 4.5 LTS da yaratilgan, 4.2 da ham ochildi (yangiroq faylligi haqida ogohlantiradi). Boshqa dasturlar uchun `blender/f35b.glb` bor.

- O'lchami haqiqiy: 1 birlik = 1 metr, uzunligi 15,6 m, burni -Y tomonda.
- Lyukni ochish: `F35B_Control` ni tanlang, Object Properties > Custom Properties ichida `fan_door_deg` ni o'zgartiring (0 yopiq, 68 ochiq).
- Tayyor kadr: 240 kadr, 24 fps. Kamera samolyot atrofida bir marta aylanadi, lyuk ochilib yopiladi.
- Kameralar: `Cam_Turntable`, `Cam_Closeup`, `Cam_Below`, `Cam_Rear`.
- Fon: `Sky above clouds` yoki `Studio grey`.
- Taglik `Stand (hidden)` kolleksiyasida yashirilgan.
- UV yoyilmasi yo'q, materiallar protsedurali.

Fayl Cycles bilan tekshirilgan, EEVEE sinalmagan. Qayta yaratish uchun 3D Builds buyrug'ining `--built` eksporti va `bpy` 4.5 kerak:

```bash
python blender/make_blend.py built.json blender
```

## Modelni qayta yaratish

```bash
pip install -r generator/requirements.txt
```

```bash
python3 generator/export.py
```

Buyruq `project/` ichidagi shakllarni qaytadan yozadi va lyuk korpusga tegmasligini tekshiradi.

Tezkor rasm olish uchun `viewer/` ichida `npm install` ni ishga tushiring, Playwright va Chromium ham kerak. Keyin `python3 generator/body.py` korpus rasmini `out/` ichiga saqlaydi.

## Aniqlik chegarasi

- Asosiy konturlar suratlardan o'lchangan, ular orasidagi korpus kesimlari taxminiy.
- Choklar naqshi soddalashtirilgan, haqiqiysining aynan nusxasi emas.
- Lyukning 68° burchagi fotodan ko'z bilan chamalangan.
- Shassi yo'q, model parvoz holatida.
- Taglikning mustahkamligi va devorlarning chop etishga yaroqliligi sinalmagan.
