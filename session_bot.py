import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import Message

# ========================================
API_ID = int(os.environ.get("API_ID", 12345))
API_HASH = os.environ.get("API_HASH", "your_api_hash")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "your_bot_token")

app = Client("session_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# User data storage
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
        "🔢 **အဆင့် ၁/၃**\n\n"
        "သင့် **API_ID** ကို ရိုက်ထည့်ပါ။"
    )

# ========================================
@app.on_message(filters.text & filters.private)
async def handle_messages(client: Client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_data:
        return
    
    step = user_data[user_id].get("step")
    text = message.text.strip()
    
    if step == "api_id":
        try:
            user_data[user_id]["api_id"] = int(text)
            user_data[user_id]["step"] = "api_hash"
            await message.reply_text(
                "🔑 **အဆင့် ၂/၃**\n\n"
                "သင့် **API_HASH** ကို ရိုက်ထည့်ပါ။"
            )
        except:
            await message.reply_text("❌ API_ID က နံပါတ်ဖြစ်ရမယ်။ ပြန်ရိုက်ပါ။")
    
    elif step == "api_hash":
        user_data[user_id]["api_hash"] = text
        user_data[user_id]["step"] = "phone"
        await message.reply_text(
            "📱 **အဆင့် ၃/၃**\n\n"
            "သင့်ဖုန်းနံပါတ်ကို ရိုက်ထည့်ပါ။\n"
            "(ဥပမာ: `+959123456789`)"
        )
    
    elif step == "phone":
        user_data[user_id]["phone"] = text
        await message.reply_text("⏳ **လုပ်ဆောင်နေပါပြီ...**\n\nကျေးဇူးပြုပြီး စောင့်ပါ။")
        
        # Run in background
        asyncio.create_task(generate_session(client, message, user_id))
    
    elif step == "otp":
        user_data[user_id]["otp"] = text
        asyncio.create_task(verify_otp(client, message, user_id))
    
    elif step == "password":
        user_data[user_id]["password"] = text
        asyncio.create_task(verify_password(client, message, user_id))

# ========================================
async def generate_session(client: Client, message: Message, user_id: int):
    try:
        api_id = user_data[user_id].get("api_id")
        api_hash = user_data[user_id].get("api_hash")
        phone = user_data[user_id].get("phone")
        
        # Start client
        user_app = Client(":memory:", api_id=api_id, api_hash=api_hash)
        await user_app.start()
        
        # Send code with error handling
        try:
            sent_code = await user_app.send_code(phone)
            user_data[user_id]["user_app"] = user_app
            user_data[user_id]["phone_code_hash"] = sent_code.phone_code_hash
            user_data[user_id]["step"] = "otp"
            
            await message.reply_text(
                "📨 **OTP ကုဒ်ထည့်ပါ**\n\n"
                "သင့်ဖုန်းကို Telegram က ပို့လိုက်တဲ့ ကုဒ် (၅ လုံး) ကို ရိုက်ထည့်ပါ။\n\n"
                "⚠️ ကုဒ်မရောက်ရင် ဖုန်းနံပါတ်ကို ပြန်စစ်ပါ။"
            )
        except Exception as e:
            await user_app.stop()
            user_data.pop(user_id, None)
            await message.reply_text(
                f"❌ **အမှား:**\n\n"
                f"`{str(e)}`\n\n"
                "💡 ဖုန်းနံပါတ် မှန်မှန်ကန်ကန် ထည့်ထားလား စစ်ပါ။\n"
                "ပုံစံ: `+959123456789`"
            )
            
    except Exception as e:
        user_data.pop(user_id, None)
        await message.reply_text(f"❌ အမှား: `{str(e)}`")

# ========================================
async def verify_otp(client: Client, message: Message, user_id: int):
    try:
        user_app = user_data[user_id].get("user_app")
        phone = user_data[user_id].get("phone")
        otp = user_data[user_id].get("otp")
        phone_code_hash = user_data[user_id].get("phone_code_hash")
        
        if not user_app:
            await message.reply_text("❌ Session ပျက်သွားတယ်။ /session နဲ့ ပြန်စလုပ်ပါ။")
            user_data.pop(user_id, None)
            return
        
        try:
            # Sign in with OTP
            await user_app.sign_in(phone, otp, phone_code_hash=phone_code_hash)
            session_string = await user_app.export_session_string()
            await user_app.stop()
            
            await message.reply_text(
                f"✅ **String Session ရရှိပါပြီ**\n\n"
                f"```{session_string}```\n\n"
                "⚠️ ဒီစာကြောင်းကို **လုံခြုံအောင် သိမ်းထားပါ**။"
            )
            user_data.pop(user_id, None)
            
        except Exception as e:
            error_msg = str(e)
            if "2FA" in error_msg or "password" in error_msg.lower():
                user_data[user_id]["step"] = "password"
                await message.reply_text(
                    "🔐 **Two-Factor Authentication (2FA)**\n\n"
                    "သင့် 2FA စကားဝှက်ကို ရိုက်ထည့်ပါ။"
                )
            elif "PHONE_NUMBER_INVALID" in error_msg:
                await user_app.stop()
                user_data.pop(user_id, None)
                await message.reply_text(
                    "❌ **ဖုန်းနံပါတ် မှားနေတယ်**\n\n"
                    "ပုံစံမှန်အောင် ပြန်စစ်ပါ။\n"
                    "ဥပမာ: `+959123456789`\n\n"
                    "/session နဲ့ ပြန်စလုပ်ပါ။"
                )
            elif "PHONE_CODE_INVALID" in error_msg:
                await message.reply_text(
                    "❌ **OTP ကုဒ် မှားနေတယ်**\n\n"
                    "ကုဒ် (၅ လုံး) ကို ပြန်စစ်ပြီး ထပ်ရိုက်ပါ။"
                )
            else:
                await user_app.stop()
                user_data.pop(user_id, None)
                await message.reply_text(f"❌ အမှား: `{error_msg}`")
                
    except Exception as e:
        user_data.pop(user_id, None)
        await message.reply_text(f"❌ အမှား: `{str(e)}`")

# ========================================
async def verify_password(client: Client, message: Message, user_id: int):
    try:
        user_app = user_data[user_id].get("user_app")
        phone = user_data[user_id].get("phone")
        otp = user_data[user_id].get("otp")
        password = user_data[user_id].get("password")
        phone_code_hash = user_data[user_id].get("phone_code_hash")
        
        if not user_app:
            await message.reply_text("❌ Session ပျက်သွားတယ်။ /session နဲ့ ပြန်စလုပ်ပါ။")
            user_data.pop(user_id, None)
            return
        
        try:
            await user_app.sign_in(phone, otp, password=password, phone_code_hash=phone_code_hash)
            session_string = await user_app.export_session_string()
            await user_app.stop()
            
            await message.reply_text(
                f"✅ **String Session ရရှိပါပြီ**\n\n"
                f"```{session_string}```\n\n"
                "⚠️ ဒီစာကြောင်းကို **လုံခြုံအောင် သိမ်းထားပါ**။"
            )
            user_data.pop(user_id, None)
            
        except Exception as e:
            await user_app.stop()
            user_data.pop(user_id, None)
            await message.reply_text(f"❌ အမှား: `{str(e)}`")
            
    except Exception as e:
        user_data.pop(user_id, None)
        await message.reply_text(f"❌ အမှား: `{str(e)}`")

# ========================================
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 String Session Generator Bot")
    print("=" * 50)
    print("✅ Bot စတင်နေပါပြီ...")
    print("=" * 50)
    app.run()
