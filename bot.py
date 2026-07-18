import requests, asyncio, time, json, traceback, re, html, os

from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram.helpers import escape_markdown

# ========= CONFIGURATION =========
BOT_TOKEN = os.environ.get("BOT_TOKEN", "7958090846:AAEyBQ-2SgHSir5FGQDTcStH0o1VR3uvG8Y")
OWNER_ID = int(os.environ.get("OWNER_ID", "1472278127"))
OWNER = "@_Loser69"

FORCE_CHANNELS = [
    "@osintbackupx"
]

USERS_FILE = "users_data.json"
BLOCKED_FILE = "blocked_users.json"
CONFIG_FILE = "bot_config.json"

USERS = set()
BLOCKED_USERS = set()
CACHE = {}
USER_MODE = {}

API_TIMEOUT = 10

BOT_CONFIG = {
    "l34k_api_key": "suryaXhacker",
    "l34k_api_url": "https://surya.suryahacker.workers.dev/?query=",
    "number_lookup_api": "https://movements-invoice-amanda-victoria.trycloudflare.com/search/number",
    "number_lookup_key": "mysecretkey123",
    "number_lookup_backup": "https://paid.proportalx.workers.dev/number?key=my&num=",
    "aadhar_lookup_api": "https://movements-invoice-amanda-victoria.trycloudflare.com/search/aadhar",
    "tg_rootx_api_url": "https://rootx-osint.in/?type=tg_num&key=Surya_Hacker&query=",
    "tg_backup_api_url": "https://tg-num-by-zxr-sourya.vercel.app/?Tgid=",
    "tg_backup_api_key": "ZXR-E7D76ADF1AF670B85CA0",
    "instagram_api_url": "https://instagram.suryajasoos.workers.dev/?username=",
    "num_to_upi_api_url": "https://zxr-num-to-upi-paid404.vercel.app/?num=",
    "num_to_upi_api_key": "ZXR-BDDC6B056CD818A107SOURYA",
    "num_to_photo_api_url": "https://numtophotoanddetails.suryahacker.workers.dev/search?mobile=",
}

STYLE_BRAND = "🔍 OSINT Lookup Bot"

# ========= LOAD/SAVE FUNCTIONS =========
def load_users():
    global USERS
    try:
        with open(USERS_FILE, "r") as f:
            data = json.load(f)
            USERS = set(data.get("users", []))
    except:
        USERS = set()

def save_users():
    try:
        with open(USERS_FILE, "w") as f:
            json.dump({"users": list(USERS)}, f)
    except:
        pass

def load_blocked():
    global BLOCKED_USERS
    try:
        with open(BLOCKED_FILE, "r") as f:
            data = json.load(f)
            BLOCKED_USERS = set(data.get("blocked", []))
    except:
        BLOCKED_USERS = set()

def save_blocked():
    try:
        with open(BLOCKED_FILE, "w") as f:
            json.dump({"blocked": list(BLOCKED_USERS)}, f)
    except:
        pass

def load_config():
    global BOT_CONFIG
    try:
        with open(CONFIG_FILE, "r") as f:
            saved_config = json.load(f)
            BOT_CONFIG.update(saved_config)
    except:
        save_config()

def save_config():
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(BOT_CONFIG, f, indent=4)
    except:
        pass

def is_owner(user_id):
    return user_id == OWNER_ID

async def report_error_to_admin(context, error_msg, user_info=None):
    try:
        error_text = f"⚠️ ERROR REPORT ⚠️\n\n"
        if user_info:
            error_text += f"👤 User: {user_info}\n"
        error_text += f"❌ Error: {error_msg}\n⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        await context.bot.send_message(OWNER_ID, error_text)
    except:
        pass

# ========= KEYBOARDS =========
def main_keyboard():
    return ReplyKeyboardMarkup(
        [
            ["🔍 Lookup Number", "🧠 TG ID to Number"],
            ["📧 Num to Gmail Name", "📁 Num to All Info"],
            ["🆚 Aadhaar Info", "👨‍👩‍👧‍👦 Aadhaar Family"],
            ["📧 Email to Num", "🌐 Website Scraper"],
            ["🚗 Vehicle to Num", "🏠 Vehicle to Address"],
            ["💳 Num 2 UPI Detail", "🆔 PAN Info"],
            ["📸 Instagram Info", "📸 Num to Photo & Details"],
            ["📊 Stats", "✨ Features"],
            ["👑 Owner"]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )

def owner_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🚫 Block User", callback_data="block_user")],
        [InlineKeyboardButton("🔓 Unblock User", callback_data="unblock_user")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="broadcast")],
        [InlineKeyboardButton("⚙️ Update API Config", callback_data="update_config")],
        [InlineKeyboardButton("📊 Total Users", callback_data="total_users")],
        [InlineKeyboardButton("🚫 Blocked Users", callback_data="blocked_users")]
    ])

# ========= VERIFICATION =========
async def check_user_joined_channels(bot, user_id: int) -> list:
    not_joined = []
    for channel in FORCE_CHANNELS:
        try:
            chat_member = await bot.get_chat_member(channel, user_id)
            if chat_member.status in ['left', 'kicked']:
                not_joined.append(channel)
        except Exception:
            not_joined.append(channel)
    return not_joined

def force_join_keyboard():
    buttons = []
    for i, channel in enumerate(FORCE_CHANNELS, 1):
        channel_url = f"https://t.me/{channel.lstrip('@')}"
        buttons.append([InlineKeyboardButton(f"📢 Channel {i}: {channel}", url=channel_url)])
    buttons.append([InlineKeyboardButton("✅ I Have Joined All", callback_data="check_force_join")])
    return InlineKeyboardMarkup(buttons)

async def send_force_join_message(update, context, user_id, first_name):
    channels_text = "\n".join([f"📢 {ch}" for ch in FORCE_CHANNELS])
    text = f"""━━━━━━━━━━━━━━━
🔒 FORCE JOIN REQUIRED
━━━━━━━━━━━━━━━

Hey {first_name}! 👋

Bot use karne ke liye pehle channel join karo:

{channels_text}

━━━━━━━━━━━━━━━
👆 Channel join karo
👇 Phir "I Have Joined All" click karo
━━━━━━━━━━━━━━━"""

    if update.message:
        await update.message.reply_text(text, reply_markup=force_join_keyboard())
    else:
        await context.bot.send_message(user_id, text, reply_markup=force_join_keyboard())

async def is_verified(user_id, context):
    not_joined = await check_user_joined_channels(context.bot, user_id)
    return len(not_joined) == 0

async def auto_delete(bot, chat_id, message_id, delay=30):
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
    except:
        pass

# ========= TG ID TO NUMBER =========
def tg_to_number(user_input):
    try:
        query = user_input.strip()
        if query.startswith('@'):
            username = query[1:]
        else:
            username = query

        api_url = f"{BOT_CONFIG['tg_rootx_api_url']}{username}"
        try:
            response = requests.get(api_url, timeout=API_TIMEOUT)
            if response.status_code == 200:
                data = response.json()
                if data.get("success") == True:
                    return {
                        "success": True,
                        "number": data.get("number"),
                        "country_code": data.get("country_code", ""),
                        "country": data.get("country", "Unknown"),
                        "tg_id": data.get("tg_id"),
                        "uid": user_input,
                        "username": username,
                        "source": "Rootx OSINT API"
                    }
        except:
            pass

        backup_url = f"{BOT_CONFIG['tg_backup_api_url']}{username}&api_key={BOT_CONFIG['tg_backup_api_key']}"
        try:
            response = requests.get(backup_url, timeout=API_TIMEOUT)
            if response.status_code == 200:
                data = response.json()
                if data.get("STATUS") == "OK" or data.get("MESSAGE") == "Data fetched successfully":
                    data_inner = data.get("DATA", {})
                    response_inner = data_inner.get("response", {})
                    data_list = response_inner.get("data", [])
                    if data_list and len(data_list) > 0:
                        first_record = data_list[0]
                        return {
                            "success": True,
                            "number": first_record.get("number"),
                            "country_code": first_record.get("country_code", ""),
                            "country": first_record.get("country", "Unknown"),
                            "tg_id": first_record.get("user_id"),
                            "uid": user_input,
                            "username": username,
                            "source": "ZXR Backup API"
                        }
        except:
            pass

        return {"success": False}
    except:
        return {"success": False}

# ========= VEHICLE INFO =========
def vehicle_info(reg_number):
    try:
        reg_clean = reg_number.strip().upper().replace(" ", "")
        url = f"https://vehicle2num.suryahacker.workers.dev/?query={reg_clean}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data and data.get("Registration Number"):
                return data
        return None
    except:
        return None

def format_vehicle_info(data):
    if not data:
        return None
    result = f"""🚗 VEHICLE INFORMATION REPORT 🚗

─────────────────────────────────
🔢 Registration: {data.get('Registration Number', 'N/A')}
🏢 RTO: {data.get('Registered RTO', 'N/A')}
🚘 Model: {data.get('Model Name', 'N/A')}
📝 Maker Model: {data.get('Maker Model', 'N/A')}
🏷️ Class: {data.get('Vehicle Class', 'N/A')}
⛽ Fuel: {data.get('Fuel Type', 'N/A')}
─────────────────────────────────
📅 Registration Date: {data.get('Registration Date', 'N/A')}
⏳ Vehicle Age: {data.get('Vehicle Age', 'N/A')}
─────────────────────────────────
📄 Insurance
🏢 Company: {data.get('Insurance Company', 'N/A')}
📆 Expiry: {data.get('Insurance Expiry', 'N/A')}
─────────────────────────────────
{STYLE_BRAND}"""
    return result

# ========= VEHICLE TO ADDRESS =========
def vehicle_to_address(reg_number):
    try:
        reg_clean = reg_number.strip().upper().replace(" ", "")
        url = f"https://vehicle.suryahacker.workers.dev/fetch?query={reg_clean}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data and data.get("success") == True:
                return data
        return None
    except:
        return None

def format_vehicle_to_address(data):
    if not data or not data.get("success"):
        return None
    vehicle_data = data.get("vehicle_data", {})
    rto_data = vehicle_data.get("rtoData", {})

    result = f"""🏠 VEHICLE TO ADDRESS REPORT 🏠

─────────────────────────────────
🔢 Registration: {vehicle_data.get('regNo', 'N/A')}
🏢 RTO: {rto_data.get('rtoName', 'N/A')}
🗺️ State: {rto_data.get('statename', 'N/A')}
─────────────────────────────────
📅 Registration Date: {vehicle_data.get('regDate', 'N/A')}
🏭 Manufacturer: {vehicle_data.get('manufacturer', 'N/A')}
🚘 Vehicle: {vehicle_data.get('vehicle', 'N/A')}
─────────────────────────────────
👤 Owner: {vehicle_data.get('owner', 'N/A')}
👴 Father: {vehicle_data.get('ownerFatherName', 'N/A')}
📍 Present Address: {vehicle_data.get('presentAddress', 'N/A')}
📍 Permanent Address: {vehicle_data.get('permAddress', 'N/A')}
─────────────────────────────────
📞 Mobile: {data.get('mobile_number', 'Not Available')}
─────────────────────────────────
{STYLE_BRAND}"""
    return result

# ========= PAN INFO =========
def pan_info(pan_number):
    try:
        pan_clean = pan_number.strip().upper().replace(" ", "")
        if len(pan_clean) != 10:
            return None
        url = f"https://pan2info.suryahacker.workers.dev/?pan={pan_clean}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data and data.get("success") == True and data.get("result"):
                return data
        return None
    except:
        return None

def format_pan_info(data):
    if not data or not data.get("success"):
        return None
    result = data.get("result", {})
    pan_info_data = result.get("pan_info", {})

    result_text = f"""🆔 PAN INFORMATION REPORT 🆔

─────────────────────────────────
📝 PAN Number: {pan_info_data.get('pan_number', 'N/A')}
👤 Name: {pan_info_data.get('name', 'N/A')}
📅 Date of Birth: {pan_info_data.get('dob', 'N/A')}
⚥ Gender: {pan_info_data.get('gender', 'N/A')}
💰 Monthly Income: ₹{pan_info_data.get('monthly_income', 'N/A')}
📞 Phone: {pan_info_data.get('phone', 'N/A')}
─────────────────────────────────
{STYLE_BRAND}"""
    return result_text

# ========= NUM 2 UPI DETAIL =========
def num_to_upi_detail(phone_number):
    try:
        clean = re.sub(r'\D', '', phone_number)
        if len(clean) == 12 and clean.startswith("91"):
            clean = clean[2:]
        url = f"{BOT_CONFIG['num_to_upi_api_url']}{clean}&api_key={BOT_CONFIG['num_to_upi_api_key']}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data and data.get("STATUS") == "SUCCESS":
                return data
        return None
    except:
        return None

def format_num_to_upi(data):
    if not data or data.get("STATUS") != "SUCCESS":
        return None
    d = data.get("DATA", {})

    result = f"""💳 NUMBER TO UPI ACCOUNT DETAIL 💳

─────────────────────────────────
👤 Account Name: {d.get('ACCOUNT NAME', 'N/A')}
📱 Phone: {d.get('PHONE', 'N/A')}
💳 VPA: {d.get('VPA', 'N/A')}
🏷️ Type: {d.get('TYPE', 'N/A')}
─────────────────────────────────
🏦 Bank: {d.get('BANK', 'N/A')}
🏛️ IFSC: {d.get('IFSC', 'N/A')}
🏛️ Branch: {d.get('BRANCH', 'N/A')}
📍 Address: {d.get('ADDRESS', 'N/A')}
🏙️ City: {d.get('CITY', 'N/A')}
🗺️ State: {d.get('STATE', 'N/A')}
─────────────────────────────────
✅ Services: UPI: {d.get('UPI', 'N/A')} | IMPS: {d.get('IMPS', 'N/A')}
─────────────────────────────────
{STYLE_BRAND}"""
    return result

# ========= NUM TO PHOTO & DETAILS =========
def num_to_photo_details(phone_number):
    try:
        clean = re.sub(r'\D', '', phone_number)
        if len(clean) == 12 and clean.startswith("91"):
            clean = clean[2:]
        if len(clean) != 10:
            return None
        url = f"{BOT_CONFIG['num_to_photo_api_url']}{clean}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            found_val = data.get("found")
            is_found = found_val is True or (isinstance(found_val, str) and found_val.lower() == "true")
            if is_found and data.get("results"):
                return data
        return None
    except:
        return None

def format_num_to_photo_details(data):
    if not data:
        return None
    found_val = data.get("found")
    is_found = found_val is True or (isinstance(found_val, str) and found_val.lower() == "true")
    if not is_found or not data.get("results"):
        return None

    results = data.get("results", [])
    mobile = data.get("mobile", "N/A")

    result_text = f"""📸 NUMBER TO PHOTO & DETAILS 📸

📱 Number: {mobile}
─────────────────────────────────
"""
    for idx, person in enumerate(results, 1):
        result_text += f"""
👤 Record {idx}
─────────────────────────────────
🆔 UID: {person.get('uid', 'N/A')}
👤 Name: {person.get('full_name', 'N/A')}
📅 DOB: {person.get('dob', 'N/A')}
⚥ Gender: {person.get('gender', 'N/A')}
📍 Address: {person.get('address', 'N/A')}
🏙️ District: {person.get('district', 'N/A')}
📷 Photo: {'✅ Available' if person.get('has_photo') else '❌ Not Available'}
─────────────────────────────────
"""
    result_text += f"\n{STYLE_BRAND}"
    return result_text

# ========= INSTAGRAM INFO =========
def instagram_info(username):
    try:
        clean_username = username.replace('@', '').strip()
        if not clean_username:
            return None
        url = f"{BOT_CONFIG['instagram_api_url']}{clean_username}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok" and data.get("profile"):
                profile = data.get("profile")
                return {
                    "username": profile.get("username", "N/A"),
                    "full_name": profile.get("full_name", "N/A"),
                    "biography": profile.get("biography", "N/A"),
                    "followers": profile.get("followers", 0),
                    "following": profile.get("following", 0),
                    "posts": profile.get("posts", 0),
                    "is_verified": profile.get("is_verified", False),
                    "is_private": profile.get("is_private", False),
                    "profile_pic_url_hd": profile.get("profile_pic_url_hd", "N/A"),
                    "external_url": profile.get("external_url", "N/A"),
                    "account_creation_year": profile.get("account_creation_year", "N/A")
                }
        return None
    except:
        return None

def format_instagram_info(data):
    if not data:
        return "❌ No data found for this username."

    username = data.get('username', 'N/A')
    full_name = data.get('full_name', 'N/A')
    biography = data.get('biography', 'N/A')
    followers = data.get('followers', 0)
    following = data.get('following', 0)
    posts = data.get('posts', 0)
    is_verified = data.get('is_verified', False)
    is_private = data.get('is_private', False)
    external_url = data.get('external_url', 'N/A')

    followers_str = f"{followers:,}" if followers > 0 else "0"
    following_str = f"{following:,}" if following > 0 else "0"
    posts_str = f"{posts:,}" if posts > 0 else "0"

    verified_badge = "✅ Verified" if is_verified else "❌ Not Verified"
    private_badge = "🔒 Private" if is_private else "🌍 Public"

    result = f"""📸 INSTAGRAM PROFILE INFO 📸

─────────────────────────────────
👤 Username: {username}
📛 Full Name: {full_name}
📝 Bio: {biography[:150] if biography != 'N/A' else 'No bio'}
─────────────────────────────────
👥 Followers: {followers_str}
📌 Following: {following_str}
📸 Posts: {posts_str}
─────────────────────────────────
{verified_badge} | {private_badge}
─────────────────────────────────
🔗 Profile: https://instagram.com/{username}
🌐 External: {external_url if external_url != 'N/A' else 'None'}
─────────────────────────────────
{STYLE_BRAND}"""
    return result

# ========= L34K OSINT API =========
def l34k_api_search(query):
    try:
        url = f"{BOT_CONFIG['l34k_api_url']}{query}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data and data.get("status") == True and data.get("data"):
                return {"status": True, "data": data.get("data", {})}
            return data
        return None
    except:
        return None

# ========= NUMBER LOOKUP =========
def number_lookup_new(number):
    try:
        clean = re.sub(r'\D', '', number)
        if len(clean) >= 10:
            num = clean[-10:]
        else:
            return None
        url = f"{BOT_CONFIG['number_lookup_api']}?number={num}&key={BOT_CONFIG['number_lookup_key']}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success" and data.get("result"):
                return data.get("result")
        return None
    except:
        return None

def number_lookup_backup(number):
    try:
        clean = re.sub(r'\D', '', number)
        if len(clean) >= 10:
            num = clean[-10:]
        else:
            return None
        url = f"{BOT_CONFIG['number_lookup_backup']}{num}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data.get("result") and isinstance(data["result"], list):
                records = []
                result_list = data["result"]
                current_record = {}
                for line in result_list:
                    if not line or line == "-----------------------------------":
                        if current_record:
                            records.append(current_record)
                            current_record = {}
                        continue
                    if "Mobile:" in line:
                        mobile = line.replace("Mobile:", "").strip()
                        if mobile and mobile != "N/A":
                            current_record["num"] = mobile
                    elif "Full name:" in line:
                        current_record["name"] = line.replace("Full name:", "").strip()
                    elif "The name of the father:" in line:
                        current_record["fname"] = line.replace("The name of the father:", "").strip()
                    elif "Address:" in line:
                        current_record["address"] = line.replace("Address:", "").strip()
                    elif "Region:" in line:
                        current_record["circle"] = line.replace("Region:", "").strip()
                    elif "Document number:" in line:
                        current_record["aadhar"] = line.replace("Document number:", "").strip()
                if current_record:
                    records.append(current_record)
                if records:
                    return records
        return None
    except:
        return None

def number_lookup_with_backup(number):
    result = number_lookup_new(number)
    if result and len(result) > 0:
        return result
    result = number_lookup_backup(number)
    if result and len(result) > 0:
        return result
    return None

def format_number_info(num, results):
    result = f"""🔍 NUMBER INTELLIGENCE REPORT 🔍

📱 Number: {num}
─────────────────────────────────
📋 Total: {len(results)} records
"""
    seen_numbers = set()
    for i, r in enumerate(results, start=1):
        mobile = r.get('num', 'N/A')
        if mobile in seen_numbers:
            continue
        seen_numbers.add(mobile)
        name = r.get('name', 'N/A')
        fname = r.get('fname', 'N/A')
        address = r.get('address', 'N/A')
        if address != 'N/A':
            address = address.replace('!!', ', ').replace('!', ', ')
            address = re.sub(r',+', ',', address)
            address = re.sub(r'\s+', ' ', address).strip()
        aadhar = r.get('aadhar', '')
        result += f"""
RECORD {i}
─────────────────────────────────
📞 Mobile: {mobile}
👤 Name: {name}
👨 Father: {fname}
📍 Address: {address}
🆔 Aadhaar: {aadhar if aadhar else 'N/A'}
─────────────────────────────────"""
    result += f"\n{STYLE_BRAND}"
    return result

# ========= NUM TO ALL INFO =========
def num_to_all_info(query):
    try:
        clean = re.sub(r'\D', '', query)
        if len(clean) == 10:
            query = "91" + clean
        elif len(clean) == 12:
            query = clean
        data = l34k_api_search(query)
        if data and data.get("status") == True:
            return data
        return None
    except:
        return None

def format_all_info(query, data):
    if not data or data.get("status") != True:
        return f"❌ No information found for {query}\n\n{STYLE_BRAND}"
    result = f"""📁 COMPREHENSIVE INFO REPORT 📁

🔍 Query: {query}
─────────────────────────────────
"""
    for source_name, source_data in data.get('data', {}).items():
        result += f"\n📂 {source_data.get('title', source_name)}\n"
        records = source_data.get('records', [])
        if records:
            for idx, record in enumerate(records[:10], 1):
                result += f"\nRecord {idx}:\n"
                for key, value in record.items():
                    if value and str(value) != 'N/A' and str(value) != 'None':
                        result += f"• {key}: {value}\n"
                result += "─────────────────────────────────\n"
    result += f"\n{STYLE_BRAND}"
    return result

# ========= EMAIL TO NUM =========
def email_to_num(email):
    try:
        data = l34k_api_search(email)
        if data and data.get("status") == True:
            return data
        return None
    except:
        return None

def format_email_info(email, data):
    if not data or data.get("status") != True:
        return f"❌ No information found for {email}\n\n{STYLE_BRAND}"
    result = f"""📧 EMAIL INTELLIGENCE REPORT 📧

📧 Email: {email}
─────────────────────────────────
"""
    for source_name, source_data in data.get('data', {}).items():
        records = source_data.get('records', [])
        if records:
            for idx, record in enumerate(records[:15], 1):
                result += f"\nRecord {idx}:\n"
                for key, value in record.items():
                    if value and str(value) != 'N/A' and str(value) != 'None':
                        result += f"• {key}: {value}\n"
                result += "─────────────────────────────────\n"
    result += f"\n{STYLE_BRAND}"
    return result

# ========= AADHAAR INFO =========
def aadhaar_info_new(aadhar_number):
    try:
        data = l34k_api_search(aadhar_number)
        if data and data.get("status") == True:
            return data
        return None
    except:
        return None

def format_aadhaar_info_new(aadhar, data):
    if not data or data.get("status") != True:
        return None
    result = f"""📄 AADHAAR INFORMATION REPORT 📄

🆔 Aadhaar No: {aadhar}
─────────────────────────────────
"""
    for source_name, source_data in data.get('data', {}).items():
        records = source_data.get('records', [])
        if records:
            for record in records:
                name = record.get('FullName', 'N/A')
                fname = record.get('FatherName', 'N/A')
                address = record.get('Adres', 'N/A')
                if address != 'N/A':
                    address = address.replace('!!', ', ').replace('!', ', ')
                    address = re.sub(r',+', ',', address)
                    address = re.sub(r'\s+', ' ', address).strip()
                result += f"""👤 Name: {name}
👴 Father: {fname}
🏠 Address: {address}
─────────────────────────────────
"""
    result += f"\n{STYLE_BRAND}"
    return result

# ========= AADHAAR FAMILY =========
def aadhaar_family_new(aadhar_number):
    try:
        aadhar_clean = aadhar_number.strip()
        if not aadhar_clean.isdigit() or len(aadhar_clean) != 12:
            return None
        url = f"https://adharfamily2.suryajasoos.workers.dev/?search=A&aadhaar={aadhar_clean}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data.get("success") == True and data.get("results"):
                return data
        return None
    except:
        return None

def format_family_info_new(data):
    if not data or data.get("success") != True:
        return None

    results = data.get("results", [])
    if not results:
        return None

    result_data = results[0]
    ration_card = result_data.get("ration_card_details", {})
    members = result_data.get("members", [])
    additional = result_data.get("additional_info", {})

    result = f"""🏠 AADHAAR FAMILY REPORT 🏠

─────────────────────────────────
💳 Ration Card No: {ration_card.get('ration_card_no', 'N/A')}
📋 Scheme: {ration_card.get('scheme_name', 'N/A')}
🏛️ State: {ration_card.get('state_name', 'N/A')}
🗺️ District: {ration_card.get('district_name', 'N/A')}
─────────────────────────────────
📊 Additional Info:
• Central Repository: {'✅ Yes' if additional.get('exists_in_central_repository') else '❌ No'}
• FPS Category: {additional.get('fps_category', 'N/A')}
• IMPDS Allowed: {'✅ Yes' if additional.get('impds_transaction_allowed') else '❌ No'}
─────────────────────────────────
👨‍👩‍👧‍👦 FAMILY MEMBERS ({len(members)})
─────────────────────────────────"""

    for idx, member in enumerate(members, start=1):
        result += f"""
👤 Member {idx}
📛 Name: {member.get('member_name', 'N/A')}
🆔 Member ID: {member.get('member_id', 'N/A')}
📌 S.No: {member.get('s_no', 'N/A')}
─────────────────────────────────"""

    result += f"\n{STYLE_BRAND}"
    return result

# ========= NUM TO GMAIL NAME =========
def num_to_gmail_name(phone_number):
    try:
        if not phone_number.startswith("+"):
            if phone_number.startswith("91"):
                phone_number = "+" + phone_number
            else:
                phone_number = "+91" + phone_number
        url = f"https://sonictartruecaller.onrender.com/search?phone={phone_number}"
        response = requests.get(url, timeout=API_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                return data
        return None
    except:
        return None

def format_gmail_info(phone, data):
    if not data or not data.get("success"):
        return None
    result = data.get("result", "")
    formatted = f"""📧 GMAIL & CONTACT REPORT 📧

📱 Number: {phone}
─────────────────────────────────
{result}
─────────────────────────────────
{STYLE_BRAND}"""
    return formatted

# ========= WEBSITE SCRAPER =========
def website_scraper(url):
    try:
        if not url.startswith("http"):
            url = "https://" + url
        api = f"https://rohit-website-scrapper-api.vercel.app/zip?url={url}"
        response = requests.get(api, timeout=API_TIMEOUT)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

# ========= BROADCAST =========
async def broadcast_message(context, message_text):
    success = 0
    fail = 0
    for user_id in USERS:
        try:
            if user_id not in BLOCKED_USERS:
                await context.bot.send_message(user_id, f"📢 ANNOUNCEMENT 📢\n\n{message_text}")
                success += 1
                await asyncio.sleep(0.05)
        except:
            fail += 1
    return success, fail

# ========= START =========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user = update.effective_user
        chat_id = user.id
        if update.effective_chat.type != "private":
            await update.message.reply_text(f"🤖 This bot only works in private chat.\n\n{STYLE_BRAND}")
            return
        if chat_id in BLOCKED_USERS:
            await update.message.reply_text(f"❌ You have been blocked.\n\nContact {OWNER}\n\n{STYLE_BRAND}")
            return
        if chat_id not in USERS:
            USERS.add(chat_id)
            save_users()
        if not await is_verified(chat_id, context):
            await send_force_join_message(update, context, chat_id, user.first_name)
            return

        text = f"""🔍 OSINT LOOKUP BOT 🔍

━━━━━━━━━━━━━━━⧫
┠ ◆ Multi-Source Intelligence
┠ ◆ Number / Aadhaar / Vehicle / UPI
┠ ◆ Instagram / PAN / Email / TG
┗━━━━━━━━━━━━━━━⧫

👑 Owner: {OWNER}
✅ UNLIMITED ACCESS - No Limits!

Use the keyboard below to start 👇"""

        await update.message.reply_text(text, reply_markup=main_keyboard())
    except Exception as e:
        await report_error_to_admin(context, f"Start Error: {str(e)}")

# ========= FORCE JOIN CALLBACK =========
async def force_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        user = query.from_user
        await query.answer("Checking... ⚡")
        not_joined = await check_user_joined_channels(context.bot, user.id)
        if not not_joined:
            await query.edit_message_text(f"""━━━━━━━━━━━━━━━
✅ ALL CHECKS PASSED!
━━━━━━━━━━━━━━━

Channel joined! 🎉
Ab bot use kar sakte ho!
Type /start to begin ✨
━━━━━━━━━━━━━━━""")
        else:
            buttons = []
            for i, channel in enumerate(not_joined, 1):
                channel_url = f"https://t.me/{channel.lstrip('@')}"
                buttons.append([InlineKeyboardButton(f"❌ Channel {i}: {channel}", url=channel_url)])
            buttons.append([InlineKeyboardButton("✅ I Have Joined All", callback_data="check_force_join")])
            await query.edit_message_text(
                f"""━━━━━━━━━━━━━━━
❌ STILL MISSING!
━━━━━━━━━━━━━━━

{len(not_joined)} channel(s) abhi join nahi kiye!

👇 Join karo phir check karo:
━━━━━━━━━━━━━━━""",
                reply_markup=InlineKeyboardMarkup(buttons)
            )
    except:
        pass

# ========= OWNER COMMANDS =========
async def owner_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user = update.effective_user
        chat_id = user.id
        if not is_owner(chat_id):
            await update.message.reply_text("❌ Unauthorized!")
            return

        text = f"""<b>👑 OWNER PANEL</b>

👥 Total Users: {len(USERS)}
🚫 Blocked Users: {len(BLOCKED_USERS)}

<b>📋 Commands:</b>
/block &lt;user_id&gt; - Block a user
/unblock &lt;user_id&gt; - Unblock a user
/broadcast &lt;message&gt; - Send to all

<b>⚙️ API Management:</b>
/set_l34k_url &lt;url&gt;
/set_num_api &lt;url&gt;
/set_aadhar_api &lt;url&gt;
/set_tg_rootx_url &lt;url&gt;
/set_instagram_url &lt;url&gt;

{html.escape(STYLE_BRAND)}"""
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=owner_keyboard())
    except Exception as e:
        await report_error_to_admin(context, f"Owner Panel Error: {str(e)}")

async def block_user_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_owner(user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("🚫 Usage: /block <user_id>")
        return
    try:
        target_id = int(context.args[0])
        if target_id == OWNER_ID:
            await update.message.reply_text("❌ Cannot block the owner!")
            return
        if target_id in BLOCKED_USERS:
            await update.message.reply_text(f"⚠️ User {target_id} is already blocked!")
            return
        BLOCKED_USERS.add(target_id)
        save_blocked()
        await update.message.reply_text(f"✅ User {target_id} blocked!\n\n{STYLE_BRAND}")
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID!")

async def unblock_user_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_owner(user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("🔓 Usage: /unblock <user_id>")
        return
    try:
        target_id = int(context.args[0])
        if target_id in BLOCKED_USERS:
            BLOCKED_USERS.remove(target_id)
            save_blocked()
            await update.message.reply_text(f"✅ User {target_id} unblocked!\n\n{STYLE_BRAND}")
        else:
            await update.message.reply_text(f"❌ User {target_id} is not blocked!")
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID!")

async def broadcast_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_owner(user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) == 0:
        await update.message.reply_text("📢 Usage: /broadcast <message>")
        return
    message = " ".join(context.args)
    status_msg = await update.message.reply_text(f"📢 Broadcasting to {len(USERS)} users...")
    success, fail = await broadcast_message(context, message)
    await status_msg.edit_text(f"✅ Broadcast Done!\n✅ Success: {success}\n❌ Failed: {fail}\n\n{STYLE_BRAND}")

# ========= CONFIG UPDATE COMMANDS =========
async def set_l34k_url_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("⚙️ Usage: /set_l34k_url <new_url>")
        return
    BOT_CONFIG['l34k_api_url'] = context.args[0]
    save_config()
    await update.message.reply_text(f"✅ L34K API URL updated!\n\n{STYLE_BRAND}")

async def set_num_api_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("⚙️ Usage: /set_num_api <new_url>")
        return
    BOT_CONFIG['number_lookup_api'] = context.args[0]
    save_config()
    await update.message.reply_text(f"✅ Number Lookup API updated!\n\n{STYLE_BRAND}")

async def set_aadhar_api_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("⚙️ Usage: /set_aadhar_api <new_url>")
        return
    BOT_CONFIG['aadhar_lookup_api'] = context.args[0]
    save_config()
    await update.message.reply_text(f"✅ Aadhaar API updated!\n\n{STYLE_BRAND}")

async def set_tg_rootx_url_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("⚙️ Usage: /set_tg_rootx_url <new_url>")
        return
    BOT_CONFIG['tg_rootx_api_url'] = context.args[0]
    save_config()
    await update.message.reply_text(f"✅ Rootx TG API updated!\n\n{STYLE_BRAND}")

async def set_instagram_url_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    if len(context.args) != 1:
        await update.message.reply_text("⚙️ Usage: /set_instagram_url <new_url>")
        return
    BOT_CONFIG['instagram_api_url'] = context.args[0]
    save_config()
    await update.message.reply_text(f"✅ Instagram API updated!\n\n{STYLE_BRAND}")

async def update_config_callback(update, context, query=None):
    try:
        user_id = update.effective_user.id if update.effective_user else query.from_user.id
        if not is_owner(user_id):
            if query: await query.edit_message_text("❌ Unauthorized!")
            return
        text = f"""⚙️ Current API Config:
━━━━━━━━━━━━━━━━━━━━
🌐 L34K: {BOT_CONFIG['l34k_api_url']}
📞 Number: {BOT_CONFIG['number_lookup_api']}
🆔 Aadhaar: {BOT_CONFIG.get('aadhar_lookup_api', 'N/A')}
🌐 TG Rootx: {BOT_CONFIG.get('tg_rootx_api_url')}
📸 Instagram: {BOT_CONFIG.get('instagram_api_url')}
━━━━━━━━━━━━━━━━━━━━

Commands:
/set_l34k_url <url>
/set_num_api <url>
/set_aadhar_api <url>
/set_tg_rootx_url <url>
/set_instagram_url <url>

{STYLE_BRAND}"""
        if query:
            await query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
    except Exception as e:
        await report_error_to_admin(context, f"Config Error: {str(e)}")

async def total_users_callback(update, context, query=None):
    try:
        user_id = update.effective_user.id if update.effective_user else query.from_user.id
        if not is_owner(user_id):
            if query: await query.edit_message_text("❌ Unauthorized!")
            return
        text = f"📊 Total Users: {len(USERS)}\n\n{STYLE_BRAND}"
        if query:
            await query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
    except:
        pass

async def blocked_users_callback(update, context, query=None):
    try:
        user_id = update.effective_user.id if update.effective_user else query.from_user.id
        if not is_owner(user_id):
            if query: await query.edit_message_text("❌ Unauthorized!")
            return
        if BLOCKED_USERS:
            blocked_list = "\n".join([f"• {uid}" for uid in BLOCKED_USERS])
            text = f"🚫 Blocked Users:\n{blocked_list}\n\nTotal: {len(BLOCKED_USERS)}\n\n{STYLE_BRAND}"
        else:
            text = f"✅ No blocked users.\n\n{STYLE_BRAND}"
        if query:
            await query.edit_message_text(text)
        else:
            await update.message.reply_text(text)
    except:
        pass

# ========= OWNER CALLBACK =========
async def owner_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        user = query.from_user
        await query.answer()
        if not is_owner(user.id):
            await query.edit_message_text("❌ Unauthorized!")
            return
        if query.data == "broadcast":
            await query.edit_message_text("📢 Use: /broadcast <message>")
        elif query.data == "block_user":
            await query.edit_message_text("🚫 Use: /block <user_id>")
        elif query.data == "unblock_user":
            await query.edit_message_text("🔓 Use: /unblock <user_id>")
        elif query.data == "update_config":
            await update_config_callback(update, context, query)
        elif query.data == "total_users":
            await total_users_callback(update, context, query)
        elif query.data == "blocked_users":
            await blocked_users_callback(update, context, query)
    except:
        pass

# ========= MAIN HANDLER =========
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if update.effective_chat.type != "private":
            return
        user = update.effective_user
        chat_id = user.id
        if chat_id in BLOCKED_USERS:
            await update.message.reply_text(f"❌ You have been blocked.\n\nContact {OWNER}\n\n{STYLE_BRAND}")
            return
        if not await is_verified(chat_id, context):
            await send_force_join_message(update, context, chat_id, user.first_name)
            return
        if update.message.text.startswith("/"):
            return
        text = update.message.text.strip()

        if text == "👑 Owner":
            await update.message.reply_text(f"👑 Owner: {OWNER}")
            return

        if text == "📊 Stats":
            await update.message.reply_text(f"📊 Stats\n\n👤 User ID: {chat_id}\n👥 Total Users: {len(USERS)}\n✅ Unlimited Access\n\n{STYLE_BRAND}")
            return

        if text == "✨ Features":
            features_text = f"""✨ ALL FEATURES ✨

╭────────────────────╮
│ 🔍 Number Lookup
│ 🧠 TG ID → Number
│ 📧 Num → Gmail Name
│ 📁 Num → All Info
│ 🆚 Aadhaar Info
│ 👨‍👩‍👧‍👦 Aadhaar Family
│ 📧 Email → Num
│ 🌐 Website Scraper
│ 🚗 Vehicle → Num
│ 🏠 Vehicle → Address
│ 💳 Num → UPI Detail
│ 📸 Instagram Info
│ 📸 Num → Photo
│ 🆔 PAN Info
╰────────────────────╯

✅ All features UNLIMITED!
👑 Owner: {OWNER}

{STYLE_BRAND}"""
            await update.message.reply_text(features_text)
            return

        # Feature modes
        if text == "🔍 Lookup Number":
            USER_MODE[chat_id] = "number"
            await update.message.reply_text("📲 Send mobile number (e.g., 9876543210)")
            return

        if text == "🧠 TG ID to Number":
            USER_MODE[chat_id] = "tg"
            await update.message.reply_text("🧠 Send Telegram User ID or Username")
            return

        if text == "📧 Num to Gmail Name":
            USER_MODE[chat_id] = "num_to_gmail"
            await update.message.reply_text("📧 Send mobile number (e.g., 9876543210)")
            return

        if text == "📁 Num to All Info":
            USER_MODE[chat_id] = "num_to_allinfo"
            await update.message.reply_text("📁 Send mobile number (10 or 12 digit)")
            return

        if text == "🆚 Aadhaar Info":
            USER_MODE[chat_id] = "aadhaar_info"
            await update.message.reply_text("🆚 Send 12-digit Aadhaar Number")
            return

        if text == "👨‍👩‍👧‍👦 Aadhaar Family":
            USER_MODE[chat_id] = "aadhaar_family"
            await update.message.reply_text("👨‍👩‍👧‍👦 Send 12-digit Aadhaar Number")
            return

        if text == "📧 Email to Num":
            USER_MODE[chat_id] = "email_to_num"
            await update.message.reply_text("📧 Send Email address")
            return

        if text == "🌐 Website Scraper":
            USER_MODE[chat_id] = "website_scraper"
            await update.message.reply_text("🌐 Send website URL (e.g., google.com)")
            return

        if text == "🚗 Vehicle to Num":
            USER_MODE[chat_id] = "vehicle"
            await update.message.reply_text("🚗 Send Vehicle Registration Number")
            return

        if text == "🏠 Vehicle to Address":
            USER_MODE[chat_id] = "vehicle_address"
            await update.message.reply_text("🏠 Send Vehicle Registration Number")
            return

        if text == "💳 Num 2 UPI Detail":
            USER_MODE[chat_id] = "num_to_upi"
            await update.message.reply_text("💳 Send mobile number")
            return

        if text == "📸 Instagram Info":
            USER_MODE[chat_id] = "instagram"
            await update.message.reply_text("📸 Send Instagram Username")
            return

        if text == "📸 Num to Photo & Details":
            USER_MODE[chat_id] = "num_to_photo"
            await update.message.reply_text("📸 Send mobile number (MP numbers only)")
            return

        if text == "🆔 PAN Info":
            USER_MODE[chat_id] = "pan_info"
            await update.message.reply_text("🆔 Send PAN Number (e.g., BOKPS7056D)")
            return

        current_mode = USER_MODE.get(chat_id, "")

        # ========= PROCESS FEATURES =========
        if current_mode == "vehicle":
            reg_number = text.strip().upper().replace(" ", "")
            if len(reg_number) < 5:
                await update.message.reply_text("❌ Invalid vehicle number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("🚗 Fetching...")
            result = vehicle_info(reg_number)
            if result:
                result_text = format_vehicle_info(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data found for: {reg_number}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "vehicle_address":
            reg_number = text.strip().upper().replace(" ", "")
            if len(reg_number) < 5:
                await update.message.reply_text("❌ Invalid vehicle number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("🏠 Fetching address...")
            result = vehicle_to_address(reg_number)
            if result:
                result_text = format_vehicle_to_address(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data found for: {reg_number}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "num_to_upi":
            phone = text.strip()
            clean_phone = re.sub(r'\D', '', phone)
            if len(clean_phone) == 12 and clean_phone.startswith("91"):
                clean_phone = clean_phone[2:]
            if len(clean_phone) != 10:
                await update.message.reply_text("❌ Invalid phone number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("💳 Fetching UPI...")
            result = num_to_upi_detail(clean_phone)
            if result:
                result_text = format_num_to_upi(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No UPI data for: {clean_phone}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "instagram":
            username = text.strip().replace('@', '')
            if len(username) < 2:
                await update.message.reply_text("❌ Invalid username!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("📸 Fetching Instagram...")
            result = instagram_info(username)
            if result:
                result_text = format_instagram_info(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data for: {username}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "num_to_photo":
            phone = text.strip()
            clean_phone = re.sub(r'\D', '', phone)
            if len(clean_phone) == 12 and clean_phone.startswith("91"):
                clean_phone = clean_phone[2:]
            if len(clean_phone) != 10:
                await update.message.reply_text("❌ Invalid phone number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("📸 Fetching photo...")
            result = num_to_photo_details(clean_phone)
            if result:
                result_text = format_num_to_photo_details(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data for: {clean_phone}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "pan_info":
            pan_number = text.strip().upper().replace(" ", "")
            if len(pan_number) != 10:
                await update.message.reply_text("❌ Invalid PAN number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("🆔 Fetching PAN...")
            result = pan_info(pan_number)
            if result:
                result_text = format_pan_info(result)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data for: {pan_number}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "tg":
            user_input = text.strip()
            msg = await update.message.reply_text("🧠 Fetching...")
            result = tg_to_number(user_input)
            if result and result.get("success"):
                result_text = f"""📱 TELEGRAM TO NUMBER

📞 Phone: {result.get('number', 'N/A')}
📡 Source: {result.get('source', 'N/A')}
─────────────────────────────────
{STYLE_BRAND}"""
                await msg.edit_text(result_text)
            else:
                await msg.edit_text(f"❌ No number found for: {user_input}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "num_to_gmail":
            phone = text.strip()
            clean_phone = re.sub(r'\D', '', phone)
            if len(clean_phone) == 10:
                clean_phone = "91" + clean_phone
            if len(clean_phone) != 12 or not clean_phone.startswith("91"):
                await update.message.reply_text("❌ Invalid phone number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("📧 Fetching...")
            result = num_to_gmail_name(clean_phone)
            if result and result.get("success"):
                result_text = format_gmail_info(clean_phone, result)
                await msg.edit_text(result_text)
            else:
                await msg.edit_text(f"❌ No data for: {clean_phone}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "num_to_allinfo":
            query = text.strip()
            clean_phone = re.sub(r'\D', '', query)
            if len(clean_phone) == 10:
                query = "91" + clean_phone
            elif len(clean_phone) == 12 and clean_phone.startswith("91"):
                query = clean_phone
            else:
                await update.message.reply_text("❌ Invalid phone number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("📁 Fetching all info...")
            result = num_to_all_info(query)
            if result and result.get("status") == True:
                result_text = format_all_info(query, result)
                await msg.edit_text(result_text)
            else:
                await msg.edit_text(f"❌ No data for: {query}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "email_to_num":
            email = text.strip().lower()
            if "@" not in email or "." not in email:
                await update.message.reply_text("❌ Invalid email!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("📧 Fetching...")
            result = email_to_num(email)
            if result and result.get("status") == True:
                result_text = format_email_info(email, result)
                await msg.edit_text(result_text)
            else:
                await msg.edit_text(f"❌ No data for: {email}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "aadhaar_family":
            aadhar_number = text.strip()
            if not aadhar_number.isdigit() or len(aadhar_number) != 12:
                await update.message.reply_text("❌ Invalid Aadhaar number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("👨‍👩‍👧‍👦 Fetching family...")
            data = aadhaar_family_new(aadhar_number)
            if data and data.get("success") == True:
                result_text = format_family_info_new(data)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No family data for: {aadhar_number}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "aadhaar_info":
            aadhar = text.strip()
            if not aadhar.isdigit() or len(aadhar) != 12:
                await update.message.reply_text("❌ Invalid Aadhaar number!")
                USER_MODE[chat_id] = ""
                return
            msg = await update.message.reply_text("🆚 Fetching Aadhaar...")
            data = aadhaar_info_new(aadhar)
            if data and data.get("status") == True:
                result_text = format_aadhaar_info_new(aadhar, data)
                if result_text:
                    await msg.edit_text(result_text)
                else:
                    await msg.edit_text(f"❌ Failed to format\n\n{STYLE_BRAND}")
            else:
                await msg.edit_text(f"❌ No data for: {aadhar}\n\n{STYLE_BRAND}")
            USER_MODE[chat_id] = ""
            return

        if current_mode == "website_scraper":
            url = text.strip()
            if not url.startswith("http"):
                url = "https://" + url
            msg = await update.message.reply_text("🌐 Scraping...")
            res = website_scraper(url)
            if res and res.get("success"):
                download_url = res.get("download_url") or res.get("local_download_url")
                if download_url:
                    result_text = f"""🌐 WEBSITE SCRAPER

🔗 URL: {res.get('domain', url)}
📦 Size: {res.get('file_size_mb', 0)} MB
📄 Files: {res.get('file_count', 0)}
📥 Download: {download_url}
─────────────────────────────────
{STYLE_BRAND}"""
                else:
                    result_text = f"❌ No download link\n\n{STYLE_BRAND}"
            else:
                result_text = f"❌ Scraping failed for: {url}\n\n{STYLE_BRAND}"
            await msg.edit_text(result_text)
            USER_MODE[chat_id] = ""
            return

        # Number Lookup (default)
        if current_mode == "number" or (text.isdigit() and len(text) >= 10):
            num = text
            # Notify owner
            try:
                await context.bot.send_message(OWNER_ID, f"📩 Query\n👤 {user.first_name} ({chat_id})\n📞 {num}")
            except:
                pass
            msg = await update.message.reply_text("🔍 Searching...")
            if num in CACHE:
                data = CACHE[num]
            else:
                data = number_lookup_with_backup(num)
                CACHE[num] = data
            if data and isinstance(data, list) and len(data) > 0:
                result_text = format_number_info(num, data)
            else:
                result_text = f"❌ No data found for: {num}\n\n{STYLE_BRAND}"
            await msg.edit_text(result_text)
            USER_MODE[chat_id] = ""
            return

        if current_mode != "":
            USER_MODE[chat_id] = ""

    except Exception as e:
        error_trace = traceback.format_exc()
        await report_error_to_admin(context, f"Error: {str(e)}\n{error_trace}")
        try:
            await update.message.reply_text(f"⚠️ Error occurred. Owner notified.\n\n{STYLE_BRAND}")
        except:
            pass

# ========= RUN =========
load_users()
load_blocked()
load_config()

print("=" * 50)
print("🔍 OSINT LOOKUP BOT STARTING...")
print(f"👑 Owner ID: {OWNER_ID}")
print(f"👥 Total Users: {len(USERS)}")
print(f"📢 Force Join: {FORCE_CHANNELS}")
print("✅ All features UNLIMITED")
print("=" * 50)

app = ApplicationBuilder().token(BOT_TOKEN).build()

# Commands
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("owner", owner_panel))
app.add_handler(CommandHandler("block", block_user_handler))
app.add_handler(CommandHandler("unblock", unblock_user_handler))
app.add_handler(CommandHandler("broadcast", broadcast_handler))
app.add_handler(CommandHandler("set_l34k_url", set_l34k_url_command))
app.add_handler(CommandHandler("set_num_api", set_num_api_command))
app.add_handler(CommandHandler("set_aadhar_api", set_aadhar_api_command))
app.add_handler(CommandHandler("set_tg_rootx_url", set_tg_rootx_url_command))
app.add_handler(CommandHandler("set_instagram_url", set_instagram_url_command))

# Callbacks
app.add_handler(CallbackQueryHandler(force_join_callback, pattern="^check_force_join$"))
app.add_handler(CallbackQueryHandler(owner_callback_handler, pattern="^(block_user|unblock_user|broadcast|update_config|total_users|blocked_users)"))

# Messages
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

print("✅ Bot is running...")
app.run_polling(allowed_updates=["message", "callback_query"])
