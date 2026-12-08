import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import os
import time
from flask import Flask
from threading import Thread

TELEGRAM_TOKEN = "9177980818:AAE_LiHRm7zHv-yQs6-Uowl3asRgA-u-_VE"
AT_ACCESS_KEY = "QR4kZ-M_iOhZA3-0aT21Nhgh0LEt22uJ"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
app = Flask('')

@app.route('/')
def home():
    return "Bot San Sale 24/7 dang hoat dong!"

def run_web():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

def unshorten_url(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.head(url, allow_redirects=True, headers=headers, timeout=5)
        return response.url
    except:
        return url

def create_at_link(original_url):
    api_url = "https://accesstrade.vn"
    headers = {"Authorization": f"Token {AT_ACCESS_KEY}", "Content-Type": "application/json"}
    payload = {"urls": [original_url]}
    try:
        res = requests.post(api_url, json=payload, headers=headers).json()
        if res.get("data") and len(res["data"]) > 0:
            return res["data"][0].get("aff_link", original_url)
    except Exception as e:
        print("Loi tao link:", e)
    return original_url

def get_vouchers(keyword="", merchant=""):
    api_url = "https://accesstrade.vn"/v1/offers_informations/coupon
    headers = {"Authorization": f"Token {AT_ACCESS_KEY}"}
    params = {"limit": 20}
    if keyword:
        params["keyword"] = keyword
    if merchant:
        params["merchant"] = merchant
    try:
        res = requests.get(api_url, headers=headers, params=params, timeout=6).json()
        return res.get("data", [])
    except:
        return []
def main_menu_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("📖 Hướng dẫn sử dụng", callback_data="huong_dan"))
    markup.row(InlineKeyboardButton("🎁 Mã 100k - 200k TK Mới (Chỉ Shopee)", callback_data="ma_shopee_moi"))
    markup.row(InlineKeyboardButton("🔥 Săn Deal giảm sâu hôm nay", callback_data="san_deal_san"))
    return markup
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "👋 **CHÀO MỪNG BẠN ĐẾN VỚI TRỢ LÝ SĂN MÃ GIẢM GIÁ TỰ ĐỘNG!**\n\n"
        "Hệ thống tự động quét voucher độc quyền từ Shopee, TikTok Shop, Lazada, Tiki... giúp bạn mua sắm tiết kiệm nhất.\n\n"
        "👇 **Chọn tính năng bên dưới hoặc dán trực tiếp link sản phẩm vào khung chat để bắt đầu:**"
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())

@bot.message_handler(commands=['huongdan'])
def cmd_guide(message):
    send_guide_text(message.chat.id)

def send_guide_text(chat_id):
    guide_text = (
        "📖 **HƯỚNG DẪN SỬ DỤNG TRỢ LÝ SĂN MÃ**\n\n"
        "🔹 **Cách 1: Quét mã theo Link sản phẩm (Khuyên dùng)**\n"
        "• Bước 1: Mở app Shopee / Lazada / TikTok Shop, chọn sản phẩm muốn mua.\n"
        "• Bước 2: Bấm nút **Chia sẻ** -> chọn **Sao chép đường dẫn**.\n"
        "• Bước 3: Dán link vào khung chat này và gửi. Bot sẽ tự động trả về mã giảm giá áp dụng được cho sản phẩm đó.\n\n"
        "🔹 **Cách 2: Tìm mã theo tên sản phẩm**\n"
        "• Gõ trực tiếp tên món đồ bạn cần tìm vào khung chat (Ví dụ: *tai nghe không dây*, *sữa rửa mặt*) để Bot lọc các deal đang giảm sâu.\n\n"
        "🔹 **Cách 3: Lấy mã người mới & Săn Deal theo sàn**\n"
        "• Bấm vào các nút tính năng bên dưới để nhận trọn bộ mã 100k - 200k Shopee hoặc xem deal hot theo từng sàn."
    )
    bot.send_message(chat_id, guide_text, parse_mode="Markdown", reply_markup=main_menu_keyboard())

@bot.message_handler(commands=['ma100k'])
def cmd_new_user_shopee(message):
    send_shopee_new_user(message.chat.id)

def send_shopee_new_user(chat_id):
    msg = bot.send_message(chat_id, "⏳ *Đang lấy link nhận gói quà 100k - 200k dành riêng cho Tài khoản mới Shopee...*", parse_mode="Markdown")
def send_shopee_new_user(chat_id):
    msg = bot.send_message(chat_id, "⏳ Đang đồng bộ kho mã Shopee 100k - 200k mới nhất...")
    all_shopee = get_vouchers(merchant="shopee")

    filtered = [
        v for v in all_shopee
        if any(k in (v.get("name", "") + str(v.get("content", ""))).lower() for k in ["mới", "đầu", "100k", "200k", "150k", "giảm"])
    ]
    display_list = filtered if filtered else all_shopee

    new_user_url = create_at_link("https://shopee.vn")
    voucher_hub_url = create_at_link("https://shopee.vn")

    reply = (
        "🎁 KHO MÃ SHOPEE 100K - 200K & MÃ TÂN THỦ MỚI NHẤT\n"
        "⚠️ Lưu ý: Mã tân thủ chỉ áp dụng cho tài khoản Shopee mới chưa phát sinh đơn hàng.\n\n"
    )
    markup = InlineKeyboardMarkup()

    if display_list:
        for v in display_list[:6]:
            title = v.get("name", "Voucher Shopee")
            code = v.get("coupon_code") or "Lưu trực tiếp trên banner"
            aff_link = v.get("aff_link") or voucher_hub_url
            reply += f"🔥 {title}\n👉 Mã: {code}\n\n"
            markup.add(InlineKeyboardButton(f"🛒 Lấy mã: {title[:24]}...", url=aff_link))
    else:
        reply += (
            "⏳ Tài khoản Accesstrade của bạn đang chờ Shopee duyệt API nên chưa trả mã tự động về đây.\n"
            "💡 Trong lúc chờ duyệt, bạn bấm trực tiếp 2 nút bên dưới để mở trang nhận gói quà 200k và kho voucher tổng trên app Shopee nhé!\n\n"
        )

    markup.add(InlineKeyboardButton("🎁 MỞ TRANG NHẬN QUÀ BẠN MỚI 200K", url=new_user_url))
    markup.add(InlineKeyboardButton("🎟 KHO MÃ GIẢM GIÁ SHOPEE HÔM NAY", url=voucher_hub_url))

    bot.edit_message_text(reply, chat_id, msg.message_id, reply_markup=markup)

    markup.add(InlineKeyboardButton("🎟 KHO MÃ GIẢM GIÁ SHOPEE HÔM NAY", url=voucher_hub_url))

    bot.edit_message_text(reply, chat_id, msg.message_id, parse_mode="Markdown", reply_markup=markup)

    send_platform_selector(message.chat.id)

def send_platform_selector(chat_id):
    text = (
        "🔥 **SĂN DEAL GIẢM SÂU HÔM NAY THEO SÀN TMĐT**\n\n"
        "Vui lòng chọn sàn thương mại điện tử bạn muốn quét mã giảm giá và deal độc quyền hôm nay:"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🧡 Sàn Shopee", callback_data="deal_shopee"),
        InlineKeyboardButton("🖤 TikTok Shop", callback_data="deal_tiktok")
    )
    markup.row(
        InlineKeyboardButton("💙 Sàn Lazada", callback_data="deal_lazada"),
        InlineKeyboardButton("🩵 Sàn Tiki", callback_data="deal_tiki")
    )
    bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    if call.data == "huong_dan":
        send_guide_text(chat_id)
    elif call.data == "ma_shopee_moi":
        send_shopee_new_user(chat_id)
    elif call.data == "san_deal_san":
        send_platform_selector(chat_id)
    elif call.data.startswith("deal_"):
        platform_map = {
            "deal_shopee": ("Shopee", "shopee", "https://shopee.vn"),
            "deal_tiktok": ("TikTok Shop", "tiktok", "https://tiktok.com"),
            "deal_lazada": ("Lazada", "lazada", "https://lazada.vn"),
            "deal_tiki": ("Tiki", "tiki", "https://tiki.vn")
        }
        p_name, p_merchant, p_url = platform_map[call.data]
        msg = bot.send_message(chat_id, f"⏳ *Đang quét mã giảm giá & deal sốc trên {p_name}...*", parse_mode="Markdown")
        vouchers = get_vouchers(merchant=p_merchant)
        reply = f"🔥 **TỔNG HỢP DEAL GIẢM SÂU HÔM NAY TRÊN {p_name.upper()}**\n\n"
        markup = InlineKeyboardMarkup()
        if vouchers:
            for v in vouchers[:5]:
                title = v.get("name", f"Ưu đãi {p_name}")
                code = v.get("coupon_code", "Giảm tự động khi thanh toán")
                aff_link = v.get("aff_link", create_at_link(p_url))
                reply += f"💥 **{title}**\n👉 Mã: `{code}` *(Chạm để copy)*\n\n"
                markup.add(InlineKeyboardButton(f"🛒 Săn ngay: {title[:25]}...", url=aff_link))
        else:
            reply += f"💡 *Các deal giảm sâu của {p_name} hôm nay đang được áp dụng trực tiếp trên trang chủ sự kiện.*\n"
            markup.add(InlineKeyboardButton(f"🚀 TRUY CẬP TRANG SALE {p_name.upper()}", url=create_at_link(p_url)))
        markup.row(InlineKeyboardButton("🔙 Chọn sàn khác", callback_data="san_deal_san"))
        bot.edit_message_text(reply, chat_id, msg.message_id, parse_mode="Markdown", reply_markup=markup)

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    text = message.text.strip()
    if "http://" in text or "https://" in text:
        msg = bot.send_message(message.chat.id, "🔍 *Đang phân tích link sản phẩm và quét mã giảm giá...*", parse_mode="Markdown")
        words = text.split()
        raw_url = next((w for w in words if w.startswith("http")), text)
        full_url = unshorten_url(raw_url)
        aff_url = create_at_link(full_url)
        merchant = ""
        platform_name = "Sàn TMĐT"
        if "shopee" in full_url:
            merchant, platform_name = "shopee", "Shopee"
        elif "lazada" in full_url:
            merchant, platform_name = "lazada", "Lazada"
        elif "tiktok" in full_url:
            merchant, platform_name = "tiktok", "TikTok Shop"
        elif "tiki" in full_url:
            merchant, platform_name = "tiki", "Tiki"
        vouchers = get_vouchers(merchant=merchant)
        reply = f"✅ **ĐÃ TÌM THẤY ƯU ĐÃI TRÊN {platform_name.upper()}!**\n\n"
        if vouchers:
            reply += "🎟 **Mã giảm giá có thể áp dụng cho đơn hàng này:**\n"
            for v in vouchers[:3]:
                code = v.get("coupon_code", "Tự động áp dụng")
                reply += f"• {v.get('name')}: `{code}`\n"
        else:
            reply += "💡 *Sản phẩm này đang nằm trong chương trình trợ giá trực tiếp trên sàn.*\n"
        reply += "\n👇 **Bấm nút bên dưới để mở ứng dụng và mua với giá ưu đãi:**"
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(f"🚀 MỞ {platform_name.upper()} & MUA NGAY", url=aff_url))
        markup.row(InlineKeyboardButton("🔥 Xem thêm Deal sàn khác", callback_data="san_deal_san"))
        bot.edit_message_text(reply, message.chat.id, msg.message_id, parse_mode="Markdown", reply_markup=markup)
    else:
        msg = bot.send_message(message.chat.id, f"🔎 *Đang quét mã giảm giá cho từ khóa:* **{text}**...", parse_mode="Markdown")
        vouchers = get_vouchers(keyword=text)
        if vouchers:
            reply = f"🎁 KẾT QUẢ TÌM KIẾM CHO '{text.upper()}':\n\n"
            markup = InlineKeyboardMarkup()
            for v in vouchers[:4]:
                code = v.get("coupon_code", "Áp dụng tại giỏ hàng")
                reply += f"🔥 {v.get('name')}\n👉 Mã: {code}\n\n"
                if v.get("aff_link"):
                    markup.add(InlineKeyboardButton(f"🛒 Săn Deal: {v.get('name')[:25]}...", url=v.get("aff_link")))
            bot.edit_message_text(reply, message.chat.id, msg.message_id, parse_mode="Markdown", reply_markup=markup)
        else:
            reply = (
                f"😅 Chưa tìm thấy mã khuyến mãi riêng cho từ khóa {text}.\n\n"
                "💡 Mẹo nhỏ: Bạn hãy mở app Shopee/TikTok/Lazada, copy link sản phẩm cụ thể dán vào đây để tôi quét chính xác voucher áp dụng cho sản phẩm đó nhé!"
            )
            bot.edit_message_text(reply, message.chat.id, msg.message_id, parse_mode="Markdown", reply_markup=main_menu_keyboard())
def start_bot():
    bot.remove_webhook()
    time.sleep(2)
    while True:
        try:
            bot.polling(none_stop=True, interval=1, timeout=20)
        except Exception as e:
            print("Loi ket noi:", e)
            time.sleep(5)

if __name__ == "__main__":
    Thread(target=start_bot, daemon=True).start()
    run_web()

