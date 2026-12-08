import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import os
import time
from flask import Flask
from threading import Thread

TELEGRAM_TOKEN = "9177980818:AAE_LiHRm7zHv-yQs6-UowI3asRgA-u-_VE"
AT_ACCESS_KEY = "QR4kZ-M_iOhZA3-0aT21Nhgh0LEt22uJ"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot San Sale 24/7 dang hoat dong!"

def run_web():
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

def unshorten_url(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        res = requests.head(url, allow_redirects=True, headers=headers, timeout=5)
        return res.url
    except:
        return url

def create_at_link(original_url):
    api_url = "https://accesstrade.vn"
    headers = {"Authorization": f"Token {AT_ACCESS_KEY}", "Content-Type": "application/json"}
    try:
        res = requests.post(api_url, json={"urls": [original_url]}, headers=headers, timeout=5).json()
        if res.get("data") and len(res["data"]) > 0:
            link = res["data"][0].get("aff_link")
            if link and link.startswith("http"):
                return link
    except:
        pass
    return original_url

def get_vouchers(keyword="", merchant=""):
    api_url = "https://accesstrade.vn"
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

def main_menu():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("📖 Hướng dẫn sử dụng", callback_data="huong_dan"))
    markup.row(InlineKeyboardButton("🎁 Mã 100k - 200k TK Mới (Chỉ Shopee)", callback_data="ma_shopee_moi"))
    markup.row(InlineKeyboardButton("🔥 Săn Deal giảm sâu hôm nay", callback_data="san_deal_san"))
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    text = (
        "👋 CHÀO MỪNG BẠN ĐẾN VỚI TRỢ LÝ SĂN MÃ GIẢM GIÁ TỰ ĐỘNG!\n\n"
        "Hệ thống tự động quét voucher độc quyền từ Shopee, TikTok Shop, Lazada, Tiki...\n\n"
        "👇 Chọn tính năng bên dưới hoặc dán trực tiếp link sản phẩm vào khung chat:"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu())

@bot.message_handler(commands=['huongdan'])
def cmd_guide(message):
    send_guide(message.chat.id)

def send_guide(chat_id):
    guide = (
        "📖 HƯỚNG DẪN SỬ DỤNG\n\n"
        "1️⃣ Quét mã theo Link: Mở app Shopee/TikTok/Lazada -> bấm Chia sẻ -> Sao chép đường dẫn -> dán vào đây.\n"
        "2️⃣ Tìm theo tên: Gõ tên món đồ cần mua (VD: tai nghe, sữa rửa mặt).\n"
        "3️⃣ Săn mã mới & Deal hot: Bấm các nút bên dưới."
    )
    bot.send_message(chat_id, guide, reply_markup=main_menu())

@bot.message_handler(commands=['ma100k'])
def cmd_ma100k(message):
    send_shopee_new_user(message.chat.id)

def send_shopee_new_user(chat_id):
    msg = bot.send_message(chat_id, "⏳ Đang đồng bộ kho mã Shopee 100k - 200k mới nhất...")
    try:
        all_shopee = get_vouchers(merchant="shopee")
        filtered = [
            v for v in all_shopee
            if any(k in (str(v.get("name", "")) + str(v.get("content", ""))).lower() for k in ["mới", "đầu", "100k", "200k", "150k", "giảm"])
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
                title = str(v.get("name", "Voucher Shopee"))
                code = str(v.get("coupon_code") or "Lưu trực tiếp trên banner")
                raw_link = str(v.get("aff_link") or "")
                valid_link = raw_link if raw_link.startswith("http") else voucher_hub_url
                reply += f"🔥 {title}\n👉 Mã: {code}\n\n"
                markup.add(InlineKeyboardButton(f"🛒 Lấy mã: {title[:22]}...", url=valid_link))
        else:
            reply += (
                "💡 Hiện Shopee đang cập nhật đợt mã nhập tay mới. Bạn hãy bấm trực tiếp 2 nút bên dưới để mở thẳng trang nhận gói quà 200k và kho voucher tổng trên app Shopee nhé!\n\n"
            )

        markup.add(InlineKeyboardButton("🎁 MỞ TRANG NHẬN QUÀ BẠN MỚI 200K", url=new_user_url))
        markup.add(InlineKeyboardButton("🎟 KHO MÃ GIẢM GIÁ SHOPEE HÔM NAY", url=voucher_hub_url))

        bot.edit_message_text(reply, chat_id, msg.message_id, reply_markup=markup)
    except Exception as e:
        bot.edit_message_text(f"⚠️ Hệ thống đang tải lại dữ liệu ({e}). Bạn bấm nút bên dưới để vào thẳng trang ưu đãi Shopee nhé!", chat_id, msg.message_id, reply_markup=main_menu())

@bot.message_handler(commands=['hotdeal'])
def cmd_hotdeal(message):
    send_platform_selector(message.chat.id)

def send_platform_selector(chat_id):
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🧡 Sàn Shopee", callback_data="deal_shopee"),
        InlineKeyboardButton("🖤 TikTok Shop", callback_data="deal_tiktok")
    )
    markup.row(
        InlineKeyboardButton("💙 Sàn Lazada", callback_data="deal_lazada"),
        InlineKeyboardButton("🩵 Sàn Tiki", callback_data="deal_tiki")
    )
    bot.send_message(chat_id, "🔥 Chọn sàn TMĐT bạn muốn săn Deal giảm sâu hôm nay:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    if call.data == "huong_dan":
        send_guide(chat_id)
    elif call.data == "ma_shopee_moi":
        send_shopee_new_user(chat_id)
    elif call.data == "san_deal_san":
        send_platform_selector(chat_id)
    elif call.data.startswith("deal_"):
        p_map = {
            "deal_shopee": ("Shopee", "shopee", "https://shopee.vn"),
            "deal_tiktok": ("TikTok Shop", "tiktok", "https://tiktok.com"),
            "deal_lazada": ("Lazada", "lazada", "https://lazada.vn"),
            "deal_tiki": ("Tiki", "tiki", "https://tiki.vn")
        }
        p_name, p_merch, p_url = p_map[call.data]
        msg = bot.send_message(chat_id, f"⏳ Đang quét deal sốc trên {p_name}...")
        try:
            vouchers = get_vouchers(merchant=p_merch)
            fallback_url = create_at_link(p_url)
            reply = f"🔥 DEAL GIẢM SÂU HÔM NAY TRÊN {p_name.upper()}\n\n"
            markup = InlineKeyboardMarkup()
            if vouchers:
                for v in vouchers[:5]:
                    title = str(v.get("name", f"Ưu đãi {p_name}"))
                    code = str(v.get("coupon_code") or "Giảm tự động")
                    raw_link = str(v.get("aff_link") or "")
                    valid_link = raw_link if raw_link.startswith("http") else fallback_url
                    reply += f"💥 {title}\n👉 Mã: {code}\n\n"
                    markup.add(InlineKeyboardButton(f"🛒 Săn ngay: {title[:22]}...", url=valid_link))
            else:
                reply += f"💡 Ưu đãi {p_name} hôm nay đang giảm trực tiếp trên trang sự kiện:\n"
                markup.add(InlineKeyboardButton(f"🚀 TRUY CẬP TRANG SALE {p_name.upper()}", url=fallback_url))
            markup.row(InlineKeyboardButton("🔙 Chọn sàn khác", callback_data="san_deal_san"))
            bot.edit_message_text(reply, chat_id, msg.message_id, reply_markup=markup)
        except Exception as e:
            bot.edit_message_text(f"⚠️ Lỗi tải dữ liệu {p_name}. Vui lòng thử lại!", chat_id, msg.message_id, reply_markup=main_menu())

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    text = message.text.strip()
    if "http://" in text or "https://" in text:
        msg = bot.send_message(message.chat.id, "🔍 Đang phân tích link và quét mã giảm giá...")
        try:
            raw_url = next((w for w in text.split() if w.startswith("http")), text)
            full_url = unshorten_url(raw_url)
            aff_url = create_at_link(full_url)
            merch, p_name = "", "Sàn TMĐT"
            if "shopee" in full_url: merch, p_name = "shopee", "Shopee"
            elif "lazada" in full_url: merch, p_name = "lazada", "Lazada"
            elif "tiktok" in full_url: merch, p_name = "tiktok", "TikTok Shop"
            elif "tiki" in full_url: merch, p_name = "tiki", "Tiki"
            vouchers = get_vouchers(merchant=merch)
            reply = f"✅ ƯU ĐÃI TÌM THẤY TRÊN {p_name.upper()}\n\n"
            if vouchers:
                for v in vouchers[:3]:
                    reply += f"🎟 {v.get('name')}: {v.get('coupon_code') or 'Tự động áp dụng'}\n"
            else:
                reply += "💡 Sản phẩm này đang được trợ giá trực tiếp trên sàn.\n"
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton(f"🚀 MỞ {p_name.upper()} & MUA NGAY", url=aff_url))
            bot.edit_message_text(reply, message.chat.id, msg.message_id, reply_markup=markup)
        except Exception as e:
            bot.edit_message_text("⚠️ Không thể phân tích link này, bạn vui lòng thử lại link khác nhé!", message.chat.id, msg.message_id, reply_markup=main_menu())
    else:
        msg = bot.send_message(message.chat.id, f"🔎 Đang tìm mã cho từ khóa: {text}...")
        try:
            vouchers = get_vouchers(keyword=text)
            if vouchers:
                reply = f"🎁 KẾT QUẢ CHO '{text.upper()}':\n\n"
                markup = InlineKeyboardMarkup()
                for v in vouchers[:4]:

title = str(v.get("name", "Voucher Shopee"))
                code = str(v.get("coupon_code") or "Lưu trực tiếp trên banner")
                raw_link = str(v.get("aff_link") or "")
                valid_link = raw_link if raw_link.startswith("http") else voucher_hub_url
                reply += f"🔥 {title}\n👉 Mã: {code}\n\n"
                markup.add(InlineKeyboardButton(f"🛒 Lấy mã: {title[:22]}...", url=valid_link))
        else:
            reply += (
                "💡 Hiện Shopee đang cập nhật đợt mã nhập tay mới. Bạn hãy bấm trực tiếp 2 nút bên dưới để mở thẳng trang nhận gói quà 200k và kho voucher tổng trên app Shopee nhé!\n\n"
            )

        markup.add(InlineKeyboardButton("🎁 MỞ TRANG NHẬN QUÀ BẠN MỚI 200K", url=new_user_url))
        markup.add(InlineKeyboardButton("🎟 KHO MÃ GIẢM GIÁ SHOPEE HÔM NAY", url=voucher_hub_url))

        bot.edit_message_text(reply, chat_id, msg.message_id, reply_markup=markup)
    except Exception as e:
        bot.edit_message_text(f"⚠️ Hệ thống đang tải lại dữ liệu ({e}). Bạn bấm nút bên dưới để vào thẳng trang ưu đãi Shopee nhé!", chat_id, msg.message_id, reply_markup=main_menu())

@bot.message_handler(commands=['hotdeal'])
def cmd_hotdeal(message):
    send_platform_selector(message.chat.id)

def send_platform_selector(chat_id):
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🧡 Sàn Shopee", callback_data="deal_shopee"),
        InlineKeyboardButton("🖤 TikTok Shop", callback_data="deal_tiktok")
    )
    markup.row(
        InlineKeyboardButton("💙 Sàn Lazada", callback_data="deal_lazada"),
        InlineKeyboardButton("🩵 Sàn Tiki", callback_data="deal_tiki")
    )
    bot.send_message(chat_id, "🔥 Chọn sàn TMĐT bạn muốn săn Deal giảm sâu hôm nay:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    if call.data == "huong_dan":
        send_guide(chat_id)
    elif call.data == "ma_shopee_moi":
        send_shopee_new_user(chat_id)
    elif call.data == "san_deal_san":
        send_platform_selector(chat_id)
    elif call.data.startswith("deal_"):
        p_map = {
            "deal_shopee": ("Shopee", "shopee", "https://shopee.vn"),
            "deal_tiktok": ("TikTok Shop", "tiktok", "https://tiktok.com"),
            "deal_lazada": ("Lazada", "lazada", "https://lazada.vn"),
            "deal_tiki": ("Tiki", "tiki", "https://tiki.vn")
        }
        p_name, p_merch, p_url = p_map[call.data]
        msg = bot.send_message(chat_id, f"⏳ Đang quét deal sốc trên {p_name}...")
        try:
            vouchers = get_vouchers(merchant=p_merch)
            fallback_url = create_at_link(p_url)
            reply = f"🔥 DEAL GIẢM SÂU HÔM NAY TRÊN {p_name.upper()}\n\n"
            markup = InlineKeyboardMarkup()
            if vouchers:
                for v in vouchers[:5]:
                    title = str(v.get("name", f"Ưu đãi {p_name}"))
                    code = str(v.get("coupon_code") or "Giảm tự động")
                    raw_link = str(v.get("aff_link") or "")
                    valid_link = raw_link if raw_link.startswith("http") else fallback_url
                    reply += f"💥 {title}\n👉 Mã: {code}\n\n"
                    markup.add(InlineKeyboardButton(f"🛒 Săn ngay: {title[:22]}...", url=valid_link))
            else:
                reply += f"💡 Ưu đãi {p_name} hôm nay đang giảm trực tiếp trên trang sự kiện:\n"
                markup.add(InlineKeyboardButton(f"🚀 TRUY CẬP TRANG SALE {p_name.upper()}", url=fallback_url))
            markup.row(InlineKeyboardButton("🔙 Chọn sàn khác", callback_data="san_deal_san"))
            bot.edit_message_text(reply, chat_id, msg.message_id, reply_markup=markup)
        except Exception as e:
            bot.edit_message_text(f"⚠️ Lỗi tải dữ liệu {p_name}. Vui lòng thử lại!", chat_id, msg.message_id, reply_markup=main_menu())

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    text = message.text.strip()
    if "http://" in text or "https://" in text:
        msg = bot.send_message(message.chat.id, "🔍 Đang phân tích link và quét mã giảm giá...")
        try:
            raw_url = next((w for w in text.split() if w.startswith("http")), text)
            full_url = unshorten_url(raw_url)
            aff_url = create_at_link(full_url)
            merch, p_name = "", "Sàn TMĐT"
            if "shopee" in full_url: merch, p_name = "shopee", "Shopee"
            elif "lazada" in full_url: merch, p_name = "lazada", "Lazada"
            elif "tiktok" in full_url: merch, p_name = "tiktok", "TikTok Shop"
            elif "tiki" in full_url: merch, p_name = "tiki", "Tiki"
            vouchers = get_vouchers(merchant=merch)
            reply = f"✅ ƯU ĐÃI TÌM THẤY TRÊN {p_name.upper()}\n\n"
            if vouchers:
                for v in vouchers[:3]:
                    reply += f"🎟 {v.get('name')}: {v.get('coupon_code') or 'Tự động áp dụng'}\n"
            else:
                reply += "💡 Sản phẩm này đang được trợ giá trực tiếp trên sàn.\n"
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton(f"🚀 MỞ {p_name.upper()} & MUA NGAY", url=aff_url))
            bot.edit_message_text(reply, message.chat.id, msg.message_id, reply_markup=markup)
        except Exception as e:
            bot.edit_message_text("⚠️ Không thể phân tích link này, bạn vui lòng thử lại link khác nhé!", message.chat.id, msg.message_id, reply_markup=main_menu())
    else:
        msg = bot.send_message(message.chat.id, f"🔎 Đang tìm mã cho từ khóa: {text}...")
        try:
            vouchers = get_vouchers(keyword=text)
            if vouchers:
                reply = f"🎁 KẾT QUẢ CHO '{text.upper()}':\n\n"
                markup = InlineKeyboardMarkup()
                for v in vouchers[:4]:
                    title = str(v.get("name", "Voucher"))
                    code = str(v.get("coupon_code") or "Áp dụng tại giỏ")
                    raw_link = str(v.get("aff_link") or "")
                    reply += f"🔥 {title}\n👉 Mã: {code}\n\n"
                    if raw_link.startswith("http"):
                        markup.add(InlineKeyboardButton(f"🛒 Săn Deal: {title[:22]}...", url=raw_link))
                bot.edit_message_text(reply, message.chat.id, msg.message_id, reply_markup=markup)
            else:
                bot.edit_message_text(f"😅 Chưa thấy mã riêng cho '{text}'. Bạn hãy dán trực tiếp link sản phẩm vào đây để tôi quét chuẩn nhất nhé!", message.chat.id, msg.message_id, reply_markup=main_menu())
        except:
            bot.edit_message_text("⚠️ Lỗi tìm kiếm từ khóa, bạn thử dán trực tiếp link sản phẩm nhé!", message.chat.id, msg.message_id, reply_markup=main_menu())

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
