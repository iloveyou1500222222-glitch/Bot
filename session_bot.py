import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import Message

# ========================================
# Environment Variables ကနေ ယူမယ်
# ========================================
API_ID = int(os.environ.get("API_ID", 12345))
API_HASH = os.environ.get("API_HASH", "your_api_hash")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "your_bot_token")

# ========================================
# Bot ကိုစတင်မယ် (asyncio အတွက် ပြင်ဆင်ပြီး)
# ========================================
app = Client("session_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# ========== /start Command ==========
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

# ========== /session Command ==========
@app.on_message(filters.command("session"))
async def session_command(client: Client, message: Message):
    try:
        # Step 1: API_ID မေးမယ်
        msg1 = await client.ask(
            chat_id=message.chat.id,
            text="🔢 **အဆင့် ၁/၄**\n\nသင့် **API_ID** ကိုထည့်ပါ။\n(ဥပမာ: `12345678`)",
            timeout=60
        )
        api_id = int(msg1.text)
        
        # Step 2: API_HASH မေးမယ်
        msg2 = await client.ask(
            chat_id=message.chat.id,
            text="🔑 **အဆင့် ၂/၄**\n\nသင့် **API_HASH** ကိုထည့်ပါ။",
            timeout=60
        )
        api_hash = msg2.text
        
        # Step 3: Phone Number မေးမယ်
        msg3 = await client.ask(
            chat_id=message.chat.id,
            text="📱 **အဆင့် ၃/၄**\n\nသင့်ဖုန်းနံပါတ်ကို ထည့်ပါ။\n(ဥပမာ: `+959123456789`)",
            timeout=60
        )
        phone = msg3.text
        
        await message.reply_text("⏳ **ကျေးဇူးပြုပြီး စောင့်ပါ...**\n\nTelegram ဆီက OTP ကုဒ်ကို တောင်းနေပါပြီ။")
        
        # String Session ထုတ်မယ်
        async with Client(":memory:", api_id=api_id, api_hash=api_hash) as user_app:
            # OTP ကုဒ် မေးမယ်
            otp_msg = await client.ask(
                chat_id=message.chat.id,
                text="📨 **OTP ကုဒ်ထည့်ပါ**\n\nသင့်ဖုန်းကို Telegram က ပို့လိုက်တဲ့ ကုဒ် (၅ လုံး) ကို ထည့်ပါ။",
                timeout=120
            )
            
            try:
                await user_app.sign_in(phone, otp_msg.text)
            except Exception as e:
                if "2FA" in str(e) or "password" in str(e).lower():
                    # 2FA ရှိရင် password မေးမယ်
                    pwd_msg = await client.ask(
                        chat_id=message.chat.id,
                        text="🔐 **Two-Factor Authentication (2FA)**\n\nသင့် 2FA စကားဝှက်ကို ထည့်ပါ။",
                        timeout=60
                    )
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
            
    except asyncio.TimeoutError:
        await message.reply_text("⏰ **အချိန်ကုန်သွားပါပြီ။**\n\n/session ကိုပြန်နှိပ်ပြီး ထပ်လုပ်ပါ။")
    except Exception as e:
        await message.reply_text(f"❌ **အမှားဖြစ်သွားတယ်:**\n\n`{str(e)}`")

# ========== Bot ကို Run ပါ (asyncio နဲ့) ==========
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 String Session Generator Bot")
    print("=" * 50)
    print("✅ Bot စတင်နေပါပြီ...")
    print("=" * 50)
    
    # Render အတွက် asyncio event loop ပြင်ဆင်မယ်
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    loop.run_until_complete(app.start())
    loop.run_forever()
