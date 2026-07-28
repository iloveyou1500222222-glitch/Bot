import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import Message

# ========================================
API_ID = int(os.environ.get("API_ID", 12345))
API_HASH = os.environ.get("API_HASH", "your_api_hash")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "your_bot_token")

app = Client("session_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# Dictionary to store user data temporarily
user_data = {}

# ========================================
@app.on_message(filters.command("start"))
async def start(client: Client, message: Message):
    await message.reply_text(
        "🤖 **String Session Generator Bot**\n\n"
        "▶️ စတင်ရန် `/session` ကိုနှိပ်ပါ။"
    )

# ========================================
@app.on_message(filters.command("session"))
async def session_command(client: Client, message: Message):
    user_id = message.from_user.id
    user_data[user_id] = {"step": "api_id"}
    await message.reply_text(
        "🔢 **အဆင့် ၁/၄**\n\n"
        "သင့် **API_ID** ကို ရိုက်ထည့်ပါ။\n"
        "(ဥပမာ: `12345678`)"
    )

# ========================================
@app.on_message(filters.text & filters.private)
async def handle_messages(client: Client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_data:
        return
    
    step = user_data[user_id].get("step")
    
    if step == "api_id":
        try:
            user_data[user_id]["api_id"] = int(message.text)
            user_data[user_id]["step"] = "api_hash"
            await message.reply_text(
                "🔑 **အဆင့် ၂/၄**\n\n"
                "သင့် **API_HASH** ကို ရိုက်ထည့်ပါ။"
            )
        except:
            await message.reply_text("❌ API_ID က နံပါတ်ဖြစ်ရမယ်။ ပြန်ရိုက်ပါ။")
    
    elif step == "api_hash":
        user_data[user_id]["api_hash"] = message.text
        user_data[user_id]["step"] = "phone"
        await message.reply_text(
            "📱 **အဆင့် ၃/၄**\n\n"
            "သင့်ဖုန်းနံပါတ်ကို ရိုက်ထည့်ပါ။\n"
            "(ဥပမာ: `+959123456789`)"
        )
    
    elif step == "phone":
        user_data[user_id]["phone"] = message.text
        user_data[user_id]["step"] = "otp"
        await message.reply_text(
            "⏳ **ကျေးဇူးပြုပြီး စောင့်ပါ...**\n\n"
            "Telegram ဆီက OTP ကုဒ်ကို တောင်းနေပါပြီ။"
        )
        
        # Start generating session in background
        asyncio.create_task(generate_session(client, message, user_id))
    
    elif step == "otp":
        user_data[user_id]["otp"] = message.text
        user_data[user_id]["step"] = "password"
        
        # Continue session generation
        asyncio.create_task(continue_session(client, message, user_id))
    
    elif step == "password":
        user_data[user_id]["password"] = message.text
        await message.reply_text("✅ လုပ်ဆောင်နေပါပြီ...")
        asyncio.create_task(finish_session(client, message, user_id))

# ========================================
async def generate_session(client: Client, message: Message, user_id: int):
    try:
        api_id = user_data[user_id].get("api_id")
        api_hash = user_data[user_id].get("api_hash")
        phone = user_data[user_id].get("phone")
        
        async with Client(":memory:", api_id=api_id, api_hash=api_hash) as user_app:
            try:
                await user_app.send_code(phone)
                user_data[user_id]["step"] = "otp"
                await message.reply_text(
                    "📨 **OTP ကုဒ်ထည့်ပါ**\n\n"
                    "သင့်ဖုန်းကို Telegram က ပို့လိုက်တဲ့ ကုဒ် (၅ လုံး) ကို ရိုက်ထည့်ပါ။"
                )
            except Exception as e:
                await message.reply_text(f"❌ အမှား: `{str(e)}`")
                user_data.pop(user_id, None)
    except Exception as e:
        await message.reply_text(f"❌ အမှား: `{str(e)}`")
        user_data.pop(user_id, None)

# ========================================
async def continue_session(client: Client, message: Message, user_id: int):
    try:
        api_id = user_data[user_id].get("api_id")
        api_hash = user_data[user_id].get("api_hash")
        phone = user_data[user_id].get("phone")
        otp = user_data[user_id].get("otp")
        
        async with Client(":memory:", api_id=api_id, api_hash=api_hash) as user_app:
            try:
                await user_app.sign_in(phone, otp)
                session_string = await user_app.export_session_string()
                
                await message.reply_text(
                    f"✅ **String Session ရရှိပါပြီ**\n\n"
                    f"```{session_string}```\n\n"
                    "⚠️ ဒီစာကြောင်းကို **လုံခြုံအောင် သိမ်းထားပါ**။"
                )
                user_data.pop(user_id, None)
                
            except Exception as e:
                if "2FA" in str(e) or "password" in str(e).lower():
                    user_data[user_id]["step"] = "password"
                    await message.reply_text(
                        "🔐 **Two-Factor Authentication (2FA)**\n\n"
                        "သင့် 2FA စကားဝှက်ကို ရိုက်ထည့်ပါ။"
                    )
                else:
                    await message.reply_text(f"❌ အမှား: `{str(e)}`")
                    user_data.pop(user_id, None)
    except Exception as e:
        await message.reply_text(f"❌ အမှား: `{str(e)}`")
        user_data.pop(user_id, None)

# ========================================
async def finish_session(client: Client, message: Message, user_id: int):
    try:
        api_id = user_data[user_id].get("api_id")
        api_hash = user_data[user_id].get("api_hash")
        phone = user_data[user_id].get("phone")
        otp = user_data[user_id].get("otp")
        password = user_data[user_id].get("password")
        
        async with Client(":memory:", api_id=api_id, api_hash=api_hash) as user_app:
            await user_app.sign_in(phone, otp, password=password)
            session_string = await user_app.export_session_string()
            
            await message.reply_text(
                f"✅ **String Session ရရှိပါပြီ**\n\n"
                f"```{session_string}```\n\n"
                "⚠️ ဒီစာကြောင်းကို **လုံခြုံအောင် သိမ်းထားပါ**။"
            )
            user_data.pop(user_id, None)
    except Exception as e:
        await message.reply_text(f"❌ အမှား: `{str(e)}`")
        user_data.pop(user_id, None)

# ========================================
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 String Session Generator Bot")
    print("=" * 50)
    print("✅ Bot စတင်နေပါပြီ...")
    print("=" * 50)
    app.run()
