import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import Message

# ========================================
# Environment Variables
# ========================================
API_ID = int(os.environ.get("API_ID", 12345))
API_HASH = os.environ.get("API_HASH", "your_api_hash")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "your_bot_token")

app = Client("session_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# ========================================
# /start Command
# ========================================
@app.on_message(filters.command("start"))
async def start(client: Client, message: Message):
    await message.reply_text(
        "🤖 **String Session Generator Bot**\n\n"
        "ဒီ Bot က သင့် Telegram အကောင့်အတွက် "
        "**String Session** ကို ထုတ်ပေးပါမယ်။\n\n"
        "▶️ စတင်ရန် `/session` ကိုနှိပ်ပါ။\n\n"
        "⚠️ **သတိပေးချက်:**\n"
        "ဒီ Session က သင့်အကောင့်ကို အပြည့်အဝ ထိန်းချုပ်နိုင်ပါတယ်။\n"
        "ဘယ်သူ့ကိုမှ မပြပါနဲ့။"
    )

# ========================================
# /session Command (ပြင်ဆင်ထားတယ်)
# ========================================
@app.on_message(filters.command("session"))
async def session_command(client: Client, message: Message):
    # User ကို စောင့်ခိုင်းမယ်
    await message.reply_text(
        "🔢 **အဆင့် ၁/၄**\n\n"
        "သင့် **API_ID** ကို အောက်မှာ ရိုက်ထည့်ပါ။\n"
        "(ဥပမာ: `12345678`)"
    )
    
    # User ရဲ့ API_ID ကို စောင့်မယ်
    api_id_msg = await client.listen(message.chat.id)
    try:
        api_id = int(api_id_msg.text)
    except:
        await message.reply_text("❌ API_ID က နံပါတ်ဖြစ်ရမယ်။ /session နဲ့ ပြန်စလုပ်ပါ။")
        return
    
    # API_HASH မေးမယ်
    await message.reply_text(
        "🔑 **အဆင့် ၂/၄**\n\n"
        "သင့် **API_HASH** ကို အောက်မှာ ရိုက်ထည့်ပါ။"
    )
    api_hash_msg = await client.listen(message.chat.id)
    api_hash = api_hash_msg.text
    
    # Phone Number မေးမယ်
    await message.reply_text(
        "📱 **အဆင့် ၃/၄**\n\n"
        "သင့်ဖုန်းနံပါတ်ကို အောက်မှာ ရိုက်ထည့်ပါ။\n"
        "(ဥပမာ: `+959123456789`)"
    )
    phone_msg = await client.listen(message.chat.id)
    phone = phone_msg.text
    
    await message.reply_text("⏳ **ကျေးဇူးပြုပြီး စောင့်ပါ...**\n\nTelegram ဆီက OTP ကုဒ်ကို တောင်းနေပါပြီ။")
    
    try:
        # Session ထုတ်မယ်
        async with Client(":memory:", api_id=api_id, api_hash=api_hash) as user_app:
            # OTP ကုဒ်မေးမယ်
            await message.reply_text(
                "📨 **OTP ကုဒ်ထည့်ပါ**\n\n"
                "သင့်ဖုန်းကို Telegram က ပို့လိုက်တဲ့ ကုဒ် (၅ လုံး) ကို ရိုက်ထည့်ပါ။"
            )
            otp_msg = await client.listen(message.chat.id)
            
            try:
                await user_app.sign_in(phone, otp_msg.text)
            except Exception as e:
                if "2FA" in str(e) or "password" in str(e).lower():
                    await message.reply_text(
                        "🔐 **Two-Factor Authentication (2FA)**\n\n"
                        "သင့် 2FA စကားဝှက်ကို ရိုက်ထည့်ပါ။"
                    )
                    pwd_msg = await client.listen(message.chat.id)
                    await user_app.sign_in(phone, otp_msg.text, password=pwd_msg.text)
            
            # Session ကိုယူမယ်
            session_string = await user_app.export_session_string()
            
            # Session ကို User ကိုပြန်ပို့မယ်
            await message.reply_text(
                f"✅ **String Session ရရှိပါပြီ**\n\n"
                f"```{session_string}```\n\n"
                "⚠️ ဒီစာကြောင်းကို **လုံခြုံအောင် သိမ်းထားပါ**။\n"
                "ဘယ်သူ့ကိုမှ မပြပါနဲ့။"
            )
            
    except Exception as e:
        await message.reply_text(f"❌ **အမှားဖြစ်သွားတယ်:**\n\n`{str(e)}`")

# ========================================
# Run Bot
# ========================================
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 String Session Generator Bot")
    print("=" * 50)
    print("✅ Bot စတင်နေပါပြီ...")
    print("=" * 50)
    
    app.run()
