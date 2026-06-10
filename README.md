# 🤖 Discord Gələn-Gedən Botu

Serverə qatılan və ayrılan üzvlər üçün bildiriş göndərən, avtomatik rol verən Discord botu.

---

## 📦 Quraşdırma

### 1. Python yüklə
Python 3.10 və ya daha yeni versiya lazımdır → https://python.org

### 2. Asılılıqları yüklə
```bash
pip install -r requirements.txt
```

### 3. Discord Developer Portal-da bot yarat
1. https://discord.com/developers/applications saytına daxil ol
2. **New Application** düyməsinə bas
3. Sol menyudan **Bot** sekmesini aç
4. **Reset Token** ilə tokenini al (bir dəfə görünür, saxla!)
5. Aşağıdakı **Privileged Gateway Intents** seçimlərini aktiv et:
   - ✅ **SERVER MEMBERS INTENT**
   - ✅ **MESSAGE CONTENT INTENT**

### 4. Botu serverə dəvət et
Sol menyudan **OAuth2 → URL Generator** aç:
- **Scopes:** `bot`, `applications.commands`
- **Bot Permissions:** `Manage Roles`, `Send Messages`, `Embed Links`, `View Channels`

Generasiya olunan URL-i brauzerə yapışdır və serverini seç.

### 5. Botu işə sal

**Windows:**
```cmd
set DISCORD_TOKEN=BURAYA_TOKENINI_YAZ
python bot.py

**PowerShell əmri
$env:DISCORD_TOKEN="tokenini_bura_yaz"
python bot.py
```

**Linux / macOS:**
```bash
export DISCORD_TOKEN=BURAYA_TOKENINI_YAZ
python bot.py
```

---

## ⚙️ Slash Əmrlər

| Əmr | Təsvir | İcazə |
|-----|--------|-------|
| `/set-join-channel #kanal` | Qatılma bildirişlərinin göndəriləcəyi kanalı təyin edir | Admin |
| `/set-leave-channel #kanal` | Ayrılma bildirişlərinin göndəriləcəyi kanalı təyin edir | Admin |
| `/set-name-style` | Bildirişdə istifadəçi adı **@handle** və ya **real ad** göstərilsin | Admin |
| `/set-join-role @rol` | Serverə qatılan **insanlara** avtomatik veriləcək rolu seçir | Admin |
| `/set-bot-role @rol` | Serverə qatılan **botlara** avtomatik veriləcək rolu seçir | Admin |
| `/settings` | Bütün cari tənzimləmələri göstərir | Admin |

---

## 📋 Xüsusiyyətlər

- 📥 **Qatılma bildirişi** — Embed formatında, üzv sayı ilə birlikdə
- 📤 **Ayrılma bildirişi** — Embed formatında, qatılma tarixi ilə
- 🎭 **Avtomatik rol** — İnsanlar üçün ayrı, botlar üçün ayrı rol
- 🏷️ **Ad növü seçimi** — İstifadəçi adı (@handle) **və ya** görünən ad
- 💾 **config.json** — Bütün tənzimləmələr avtomatik saxlanılır

---

## 📁 Fayl strukturu

```
discord_bot/
├── bot.py           # Əsas bot faylı
├── requirements.txt # Asılılıqlar
├── config.json      # Avtomatik yaradılır (silmə!)
└── README.md        # Bu fayl
```

---

## ⚠️ Qeydlər

- Bot rolunun **yuxarıda** olması lazımdır ki, rol verə bilsin
- `config.json` faylını silmə — tənzimləmələrin hamısı orada saxlanılır
- Hər server üçün tənzimləmələr **ayrı-ayrı** saxlanılır (multi-server dəstəyi var)
