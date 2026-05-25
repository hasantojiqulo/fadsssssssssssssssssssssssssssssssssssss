import os
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
import yt_dlp

# --- SIZNING TELEGRAM API MA'LUMOTLARINGIZ ---
API_ID = 33255751
API_HASH = "0b819489997c5c75cfcc4d1c4f6fa6a9"

# Userbot (Mijoz) sessiyasini yaratamiz
app = Client("downloader_session", api_id=API_ID, api_hash=API_HASH)

# Videoni internetdan yuklab olish funksiyasi
def download_video(url):
    ydl_opts = {
        # Eng yaxshi sifatdagi MP4 formatini tanlash
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'downloads/%(title)s.%(ext)s',  # 'downloads' papkasiga saqlash
        'quiet': True,
        'no_warnings': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return filename

# Skript faqat SIZ yuborgan va ichida havola (http/https) bo'lgan xabarlarni tutib oladi
@app.on_message(filters.me & (filters.regex(r"http://") | filters.regex(r"https://")))
async def handle_links(client: Client, message: Message):
    url = message.text
    
    # Birinchi bo'lib yuborgan xabaringiz matnini holatga qarab o'zgartiramiz
    await message.edit_text("⏳ *Havola aniqlandi. Video yuklab olinmoqda...*")
    
    try:
        # Asosiy dastur qotib qolmasligi uchun yuklashni alohida fonda bajaramiz
        loop = asyncio.get_event_loop()
        file_path = await loop.run_in_executor(None, download_video, url)
        
        if os.path.exists(file_path):
            await message.edit_text("🚀 *Video yuklab bo'lindi. Telegram'ga jo'natilmoqda...*")
            
            # Videoni xuddi o'zingiz chatga tashlagandek yuborish
            await message.reply_video(
                video=file_path,
                caption=f"✅ Yuklandi!\n🔗 Manba: {url}"
            )
            
            # Asl yuborgan havola matnini o'chirib tashlaymiz (chat toza turishi uchun)
            await message.delete()
            
            # Kompyuter (yoki server) xotirasida joy qolishi uchun yuklangan faylni o'chiramiz
            os.remove(file_path)
        else:
            await message.edit_text("❌ X