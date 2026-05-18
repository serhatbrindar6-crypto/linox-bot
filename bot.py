import asyncio
import logging
import re
import sqlite3
from typing import Optional

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from database import init_db
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

BOT_TOKEN = "8735945485:AAEtOwDVws0y5rSa8es-bhqlDjyAIChU14A"
ADMIN_TELEGRAM_ID = 8735945485
DB_PATH = "linox_bot.db"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

storage = MemoryStorage()
dp = Dispatcher(storage=storage)
bot = Bot(token=BOT_TOKEN)


class Form(StatesGroup):
    language_selection = State()
    service_selection = State()
    order_details = State()
    share_location = State()
    payment_method = State()
    admin_action = State()
    add_driver_id = State()
    remove_driver_id = State()
    add_partner_details = State()
    remove_partner_id = State()


LANGUAGES = {
    "ku": {
        "welcome": "Silav! Hûn bi xêr hatin Linox Derik!",
        "choose_lang": "Ji kerema xwe zimanê xwe hilbijêrin:",
        "main_menu": "Ev menuya sereke ye:",
        "medicine": "💊 Derman",
        "restaurant": "🍔 Restoran",
        "taxi": "🚕 Taksî",
        "my_orders": "📦 Siparişên Min",
        "support": "❓ Piştgirî",
        "choose_service": "Ji kerema xwe xizmetek hilbijêrin:",
        "medicine_order_prompt": "Ji kerema xwe navê derman binivîsin an wêneyek reçeteya xwe bar bikin.",
        "restaurant_order_prompt": "Ji kerema xwe hûrguliyên xwarina xwe binivîsin.",
        "taxi_order_prompt": "Ji kerema xwe cîhê hildanê û cîhê daxistinê binivîsin.",
        "share_location_prompt": "Ji kerema xwe cîhê xwe parve bikin.",
        "order_received": "Sipariş #{} hat wergirtin! Em bi dermanxaneyan re kontrol dikin. Texmînî radestkirin: {}-{} deqe.",
        "order_accepted_driver": "Sipariş #{} ji hêla ajokar ve hate qebûl kirin.",
        "order_picked_up_driver": "Sipariş #{} ji hêla ajokar ve hate hildan.",
        "order_delivered_driver": "Sipariş #{} hate radest kirin.",
        "new_order_notification": "🚨 SIPARIŞA NÛ #{}\nJi: {}\nJi bo: {}\nMesref: {} SYP",
        "accept_order": "✅ Siparişê Qebûl Bike",
        "order_accepted": "Sipariş #{} ya we ye!",
        "pickup_location": "Cîhê hildanê:",
        "delivery_location": "Cîhê radestkirinê:",
        "picked_up": "📦 Hate Hildan",
        "delivered": "🏁 Hate Radest Kirin",
        "total_to_collect": "Bi tevahî berhevkirin:",
        "payment_method_prompt": "Ji kerema xwe rêbaza dravdanê hilbijêrin:",
        "cash_on_delivery": "Pere li ser radestkirinê",
        "bank_transfer": "Veguheztina Bankê",
        "bank_details": "Hûrguliyên Hesabê Bankê:\nNavê Bankê: Banka Navendî ya Sûriyê\nHejmara Hesabê: 123456789\nNavê Xwediyê Hesabê: Linox Delivery",
        "admin_menu": "Menuya Rêveberiyê:",
        "view_orders": "Siparişên Çalak Bibîne",
        "add_driver": "Ajokar Zêde Bike",
        "remove_driver": "Ajokar Rake",
        "add_partner": "Hevkar Zêde Bike",
        "remove_partner": "Hevkar Rake",
        "enter_driver_id": "Ji kerema xwe IDya Telegram ya ajokar binivîsin ku hûn lê zêde bikin:",
        "driver_added": "Ajokar {} bi serkeftî hate zêdekirin.",
        "driver_removed": "Ajokar {} bi serkeftî hate rakirin.",
        "enter_partner_details": "Ji kerema xwe hûrguliyên hevkar binivîsin (Nav, Cîh, Têkilî, ID Xizmetê):",
        "partner_added": "Hevkar {} bi serkeftî hate zêdekirin.",
        "partner_removed": "Hevkar {} bi serkeftî hate rakirin.",
        "invalid_input": "Têketina nederbasdar. Ji kerema xwe dîsa biceribînin.",
        "enter_partner_id": "Ji kerema xwe IDya hevkar binivîsin ku hûn lê rakin:",
        "order_already_accepted": "Sipariş berê hate qebûl kirin an tune ye.",
        "order_not_found_or_not_assigned": "Sipariş nehat dîtin an ji we re nehatiye destnîşankirin.",
        "no_active_orders": "Niha siparişên çalak tune ne.",
        "order_details": "Sipariş #{}\nXizmet: {}\nRewş: {}\nMiştirî: {}\nAjokar: {}\nHûrgulî: {}\nCîhê Miştirî: {}\nMîqdara Tevahî: {} SYP\nRêbaza Dravdanê: {}",
    },
    "ar": {
        "welcome": "أهلاً بك في لينوكس ديريك!",
        "choose_lang": "الرجاء اختيار لغتك:",
        "main_menu": "هذه هي القائمة الرئيسية:",
        "medicine": "💊 أدوية",
        "restaurant": "🍔 مطعم",
        "taxi": "🚕 تاكسي",
        "my_orders": "📦 طلباتي",
        "support": "❓ دعم",
        "choose_service": "الرجاء اختيار خدمة:",
        "medicine_order_prompt": "الرجاء كتابة اسم الدواء أو تحميل صورة وصفتك الطبية.",
        "restaurant_order_prompt": "الرجاء كتابة تفاصيل طلب طعامك.",
        "taxi_order_prompt": "الرجاء كتابة موقع الالتقاء وموقع التسليم.",
        "share_location_prompt": "الرجاء مشاركة موقعك.",
        "order_received": "تم استلام الطلب #{}! نحن نتحقق مع الصيدليات. التوصيل المقدر: {}-{} دقيقة.",
        "order_accepted_driver": "تم قبول الطلب #{} من قبل السائق.",
        "order_picked_up_driver": "تم استلام الطلب #{} من قبل السائق.",
        "order_delivered_driver": "تم تسليم الطلب #{}.",
        "new_order_notification": "🚨 طلب جديد #{}\nمن: {}\nإلى: {}\nالرسوم: {} ليرة سورية",
        "accept_order": "✅ قبول الطلب",
        "order_accepted": "الطلب #{} لك!",
        "pickup_location": "موقع الالتقاء:",
        "delivery_location": "موقع التسليم:",
        "picked_up": "📦 تم الاستلام",
        "delivered": "🏁 تم التسليم",
        "total_to_collect": "المبلغ الإجمالي للتحصيل:",
        "payment_method_prompt": "الرجاء اختيار طريقة الدفع:",
        "cash_on_delivery": "الدفع عند الاستلام",
        "bank_transfer": "تحويل بنكي",
        "bank_details": "تفاصيل الحساب المصرفي:\nاسم البنك: المصرف المركزي السوري\nرقم الحساب: 123456789\nاسم صاحب الحساب: Linox Delivery",
        "admin_menu": "قائمة الإدارة:",
        "view_orders": "عرض الطلبات النشطة",
        "add_driver": "إضافة سائق",
        "remove_driver": "إزالة سائق",
        "add_partner": "إضافة شريك",
        "remove_partner": "إزالة شريك",
        "enter_driver_id": "الرجاء إدخال معرف Telegram الخاص بالسائق لإضافته:",
        "driver_added": "تمت إضافة السائق {} بنجاح.",
        "driver_removed": "تمت إزالة السائق {} بنجاح.",
        "enter_partner_details": "الرجاء إدخال تفاصيل الشريك (الاسم، الموقع، جهة الاتصال، معرف الخدمة):",
        "partner_added": "تمت إضافة الشريك {} بنجاح.",
        "partner_removed": "تمت إزالة الشريك {} بنجاح.",
        "invalid_input": "إدخال غير صالح. الرجاء المحاولة مرة أخرى.",
        "enter_partner_id": "الرجاء إدخال معرف الشريك لإزالته:",
        "order_already_accepted": "الطلب مقبول بالفعل أو غير موجود.",
        "order_not_found_or_not_assigned": "الطلب غير موجود أو غير مخصص لك.",
        "no_active_orders": "لا توجد طلبات نشطة حاليًا.",
        "order_details": "الطلب #{}\nالخدمة: {}\nالحالة: {}\nالعميل: {}\nالسائق: {}\nالتفاصيل: {}\nموقع العميل: {}\nالمبلغ الإجمالي: {} ليرة سورية\nطريقة الدفع: {}",
    },
    "syr": {
        "welcome": "ܫܠܡܐ! ܒܪܝܟܬܘܢ ܠܠܝܢܘܟܣ ܕܝܪܝܟ!",
        "choose_lang": "ܡܢ فضلك، ܓܒܝ ܠܫܢܟ:",
        "main_menu": "ܗܕܐ ܗܝ ܡܢܝܘ ܪܝܫܝܬܐ:",
        "medicine": "💊 ܨܡܡܢ̈ܐ",
        "restaurant": "🍔 ܐܟܠܒܝܬܐ",
        "taxi": "🚕 ܛܟܣܝ",
        "my_orders": "📦 ܦܘܩܕܢ̈ܝ",
        "support": "❓ ܣܘܝܥܐ",
        "choose_service": "ܡܢ فضلك، ܓܒܝ ܚܕܡܬܐ:",
        "medicine_order_prompt": "ܡܢ فضلك، ܟܬܘܒ ܫܡܐ ܕܨܡܡܢܐ ܐܘ ܫܩܘܠ ܨܘܪܬܐ ܕܘܪ̈ܝܬܐ ܕܝܠܟ.",
        "restaurant_order_prompt": "ܡܢ فضلك، ܟܬܘܒ ܦܪ̈ܝܫܘܬܐ ܕܦܘܩܕܢܐ ܕܐܟܠܟ.",
        "taxi_order_prompt": "ܡܢ فضلك، ܟܬܘܒ ܐܬܪܐ ܕܫܩܠܬܐ ܘܐܬܪܐ ܕܡܘܬܒܬܐ.",
        "share_location_prompt": "ܡܢ فضلك، ܫܬܦ ܐܬܪܟ.",
        "order_received": "ܦܘܩܕܢܐ #{} ܐܬܩܒܠ! ܚܢܢ ܚܙܝܢܢ ܥܡ ܨܝܕܠܝܘܬܐ. ܡܘܬܒܬܐ ܡܬܚܙܝܢܝܬܐ: {}-{} ܕܩܝܩܐ.",
        "order_accepted_driver": "ܦܘܩܕܢܐ #{} ܐܬܩܒܠ ܡܢ ܫܘܦܪܐ.",
        "order_picked_up_driver": "ܦܘܩܕܢܐ #{} ܐܬܫܩܠ ܡܢ ܫܘܦܪܐ.",
        "order_delivered_driver": "ܦܘܩܕܢܐ #{} ܐܬܡܘܬܒ.",
        "new_order_notification": "🚨 ܦܘܩܕܢܐ ܚܕܬܐ #{}\nܡܢ: {}\nܠ: {}\nܐܓܪܐ: {} ܠܝܪܐ ܣܘܪܝܝܬܐ",
        "accept_order": "✅ ܩܒܠ ܦܘܩܕܢܐ",
        "order_accepted": "ܦܘܩܕܢܐ #{} ܕܝܠܟ!",
        "pickup_location": "ܐܬܪܐ ܕܫܩܠܬܐ:",
        "delivery_location": "ܐܬܪܐ ܕܡܘܬܒܬܐ:",
        "picked_up": "📦 ܐܬܫܩܠ",
        "delivered": "🏁 ܐܬܡܘܬܒ",
        "total_to_collect": "ܟܠ ܡܕܡ ܕܡܬܟܢܫ:",
        "payment_method_prompt": "ܡܢ فضلك، ܓܒܝ ܪܓܬܐ ܕܦܘܪܥܐ:",
        "cash_on_delivery": "ܦܘܪܥܐ ܥܠ ܡܘܬܒܬܐ",
        "bank_transfer": "ܫܘܚܠܦܐ ܒܢܩܝܪܐ",
        "bank_details": "ܦܪ̈ܝܫܘܬܐ ܕܚܘܫܒܢܐ ܒܢܩܝܪܐ:\nܫܡܐ ܕܒܢܩܝܪܐ: ܒܢܩܝܪܐ ܡܪܟܙܝܐ ܕܣܘܪܝܐ\nܪܩܡܐ ܕܚܘܫܒܢܐ: 123456789\nܫܡܐ ܕܡܪܐ ܚܘܫܒܢܐ: Linox Delivery",
        "admin_menu": "ܡܢܝܘ ܕܡܕܒܪܢܘܬܐ:",
        "view_orders": "ܚܙܝ ܦܘܩܕܢ̈ܐ ܚܝ̈ܐ",
        "add_driver": "ܐܘܣܦ ܫܘܦܪܐ",
        "remove_driver": "ܫܩܘܠ ܫܘܦܪܐ",
        "add_partner": "ܐܘܣܦ ܫܘܬܦܐ",
        "remove_partner": "ܫܩܘܠ ܫܘܬܦܐ",
        "enter_driver_id": "ܡܢ فضلك، ܟܬܘܒ ID ܕ Telegram ܕܫܘܦܪܐ ܠܡܘܣܦܬܐ:",
        "driver_added": "ܫܘܦܪܐ {} ܐܬܘܣܦ ܒܙܕܝܩܘܬܐ.",
        "driver_removed": "ܫܘܦܪܐ {} ܐܬܫܩܠ ܒܙܕܝܩܘܬܐ.",
        "enter_partner_details": "ܡܢ فضلك، ܟܬܘܒ ܦܪ̈ܝܫܘܬܐ ܕܫܘܬܦܐ (ܫܡܐ، ܐܬܪܐ، ܬܚܘܝܬܐ، ID ܕܚܕܡܬܐ):",
        "partner_added": "ܫܘܬܦܐ {} ܐܬܘܣܦ ܒܙܕܝܩܘܬܐ.",
        "partner_removed": "ܫܘܬܦܐ {} ܐܬܫܩܠ ܒܙܕܝܩܘܬܐ.",
        "invalid_input": "ܬܚܘܝܬܐ ܠܐ ܬܩܢܬܐ. ܡܢ فضلك، ܨܒܐ ܕܬܘܒ.",
        "enter_partner_id": "ܡܢ فضلك، ܟܬܘܒ ID ܕܫܘܬܦܐ ܠܡܫܩܠܬܐ:",
        "order_already_accepted": "ܦܘܩܕܢܐ ܐܬܩܒܠ ܡܢ ܩܕܝܡ ܐܘ ܠܝܬ.",
        "order_not_found_or_not_assigned": "ܦܘܩܕܢܐ ܠܐ ܐܫܬܟܚ ܐܘ ܠܐ ܐܬܡܢܝ ܠܟ.",
        "no_active_orders": "ܠܝܬ ܦܘܩܕܢ̈ܐ ܚܝ̈ܐ ܗܫܐ.",
        "order_details": "ܦܘܩܕܢܐ #{}\nܚܕܡܬܐ: {}\nܚܠܬܐ: {}\nܙܒܘܢܐ: {}\nܫܘܦܪܐ: {}\nܦܪ̈ܝܫܘܬܐ: {}\nܐܬܪܐ ܕܙܒܘܢܐ: {}\nܡܕܡ ܟܠܢܝܐ: {} ܠܝܪܐ ܣܘܪܝܝܬܐ\nܪܓܬܐ ܕܦܘܪܥܐ: {}",
    },
}

SERVICE_BY_BUTTON = {
    LANGUAGES["ku"]["medicine"]: 1,
    LANGUAGES["ar"]["medicine"]: 1,
    LANGUAGES["syr"]["medicine"]: 1,
    LANGUAGES["ku"]["restaurant"]: 2,
    LANGUAGES["ar"]["restaurant"]: 2,
    LANGUAGES["syr"]["restaurant"]: 2,
    LANGUAGES["ku"]["taxi"]: 3,
    LANGUAGES["ar"]["taxi"]: 3,
    LANGUAGES["syr"]["taxi"]: 3,
}
SERVICE_PROMPT_KEY = {
    1: "medicine_order_prompt",
    2: "restaurant_order_prompt",
    3: "taxi_order_prompt",
}
MY_ORDERS_BUTTONS = [LANGUAGES[lang]["my_orders"] for lang in LANGUAGES]
SUPPORT_BUTTONS = [LANGUAGES[lang]["support"] for lang in LANGUAGES]
ADMIN_MENU_BUTTONS = [LANGUAGES[lang]["admin_menu"] for lang in LANGUAGES]
VIEW_ORDERS_BUTTONS = [LANGUAGES[lang]["view_orders"] for lang in LANGUAGES]
ADD_DRIVER_BUTTONS = [LANGUAGES[lang]["add_driver"] for lang in LANGUAGES]
REMOVE_DRIVER_BUTTONS = [LANGUAGES[lang]["remove_driver"] for lang in LANGUAGES]
ADD_PARTNER_BUTTONS = [LANGUAGES[lang]["add_partner"] for lang in LANGUAGES]
REMOVE_PARTNER_BUTTONS = [LANGUAGES[lang]["remove_partner"] for lang in LANGUAGES]
ACCEPT_ORDER_BUTTONS = [LANGUAGES[lang]["accept_order"] for lang in LANGUAGES]
PICKED_UP_BUTTONS = [LANGUAGES[lang]["picked_up"] for lang in LANGUAGES]
DELIVERED_BUTTONS = [LANGUAGES[lang]["delivered"] for lang in LANGUAGES]


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_text(lang_code: Optional[str], key: str) -> str:
    return LANGUAGES.get(lang_code or "ar", LANGUAGES["ar"]).get(key, key)


def get_language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Kurdî (Kurmanji)", callback_data="lang_ku")],
            [InlineKeyboardButton(text="العربية", callback_data="lang_ar")],
            [InlineKeyboardButton(text="ܣܘܪܝܝܐ", callback_data="lang_syr")],
        ]
    )


def make_reply_keyboard(rows: list[list[str]], one_time_keyboard: bool = True) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
        resize_keyboard=True,
        one_time_keyboard=one_time_keyboard,
    )


def get_main_menu_keyboard(lang_code: str) -> ReplyKeyboardMarkup:
    return make_reply_keyboard(
        [
            [get_text(lang_code, "medicine"), get_text(lang_code, "restaurant"), get_text(lang_code, "taxi")],
            [get_text(lang_code, "my_orders"), get_text(lang_code, "support")],
        ]
    )


def get_service_selection_keyboard(lang_code: str) -> ReplyKeyboardMarkup:
    return make_reply_keyboard(
        [[get_text(lang_code, "medicine"), get_text(lang_code, "restaurant"), get_text(lang_code, "taxi")]]
    )


def get_payment_method_keyboard(lang_code: str) -> ReplyKeyboardMarkup:
    return make_reply_keyboard([[get_text(lang_code, "cash_on_delivery"), get_text(lang_code, "bank_transfer")]])


def get_admin_menu_keyboard(lang_code: str) -> ReplyKeyboardMarkup:
    return make_reply_keyboard(
        [
            [get_text(lang_code, "view_orders"), get_text(lang_code, "add_driver"), get_text(lang_code, "remove_driver")],
            [get_text(lang_code, "add_partner"), get_text(lang_code, "remove_partner")],
        ]
    )


def get_driver_order_keyboard(lang_code: str, order_id: int, status: str = "pending") -> ReplyKeyboardMarkup:
    if status == "accepted":
        button_text = f"{get_text(lang_code, 'picked_up')} #{order_id}"
    elif status == "picked_up":
        button_text = f"{get_text(lang_code, 'delivered')} #{order_id}"
    else:
        button_text = f"{get_text(lang_code, 'accept_order')} #{order_id}"
    return make_reply_keyboard([[button_text]], one_time_keyboard=False)


def get_user(user_id: int) -> Optional[sqlite3.Row]:
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_user_language(user_id: int) -> str:
    user = get_user(user_id)
    return user["language"] if user and user["language"] else "ar"


def get_user_role(user_id: int) -> Optional[str]:
    user = get_user(user_id)
    return user["role"] if user else None


def extract_order_id(text: Optional[str]) -> Optional[int]:
    if not text:
        return None
    match = re.search(r"#(\d+)", text)
    return int(match.group(1)) if match else None


def insert_initial_services() -> None:
    services_to_insert = [
        (1, "Medicine", "Derman", "أدوية", "ܨܡܡܢ̈ܐ"),
        (2, "Restaurant", "Restoran", "مطعم", "ܐܟܠܒܝܬܐ"),
        (3, "Taxi", "Taksî", "تاكسي", "ܛܟܣܝ"),
    ]
    with get_db_connection() as conn:
        conn.executemany(
            "INSERT OR IGNORE INTO services (id, name_en, name_ku, name_ar, name_syr) VALUES (?, ?, ?, ?, ?)",
            services_to_insert,
        )
        conn.commit()


async def notify_drivers(order_id: int, service_name: str, customer_location: str, total_amount: str = "N/A") -> None:
    with get_db_connection() as conn:
        drivers = conn.execute("SELECT id, language FROM users WHERE role = ?", ("driver",)).fetchall()

    for driver in drivers:
        lang_code = driver["language"] or "ar"
        text = get_text(lang_code, "new_order_notification").format(order_id, customer_location, service_name, total_amount)
        try:
            await bot.send_message(
                driver["id"],
                text,
                reply_markup=get_driver_order_keyboard(lang_code, order_id, status="pending"),
            )
        except Exception as exc:
            logger.warning("Could not notify driver %s about order %s: %s", driver["id"], order_id, exc)


@dp.message(Command("start"))
async def send_welcome(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    user = get_user(user_id)

    if user:
        lang_code = user["language"] or "ar"
        if user["role"] == "admin":
            await message.reply(get_text(lang_code, "admin_menu"), reply_markup=get_admin_menu_keyboard(lang_code))
        else:
            await message.reply(get_text(lang_code, "welcome"), reply_markup=get_main_menu_keyboard(lang_code))
        return

    await message.reply(
        "Welcome to Linox Derik! Please choose your language:\n"
        "أهلاً بك في لينوكس ديريك! الرجاء اختيار لغتك:\n"
        "ܒܪܝܟܬܘܢ ܠܠܝܢܘܟܣ ܕܝܪܝܟ! ܡܢ فضلك، ܓܒܝ ܠܫܢܟ:",
        reply_markup=get_language_keyboard(),
    )
    await state.set_state(Form.language_selection)


@dp.callback_query(Form.language_selection, F.data.startswith("lang_"))
async def process_language_selection(callback_query: types.CallbackQuery, state: FSMContext) -> None:
    user_id = callback_query.from_user.id
    lang_code = callback_query.data.split("_", maxsplit=1)[1]
    if lang_code not in LANGUAGES:
        await callback_query.answer()
        return

    role = "admin" if user_id == ADMIN_TELEGRAM_ID else "customer"
    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO users (id, role, language) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET role = excluded.role, language = excluded.language",
            (user_id, role, lang_code),
        )
        conn.commit()

    if role == "admin":
        await bot.send_message(user_id, get_text(lang_code, "admin_menu"), reply_markup=get_admin_menu_keyboard(lang_code))
    else:
        await bot.send_message(user_id, get_text(lang_code, "welcome"), reply_markup=get_main_menu_keyboard(lang_code))

    await state.clear()
    await callback_query.answer()


@dp.message(F.text.in_(MY_ORDERS_BUTTONS))
async def handle_my_orders(message: types.Message) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    with get_db_connection() as conn:
        orders = conn.execute(
            "SELECT o.id, s.name_en, o.status, o.created_at "
            "FROM orders o JOIN services s ON o.service_id = s.id "
            "WHERE o.customer_id = ? ORDER BY o.created_at DESC LIMIT 5",
            (user_id,),
        ).fetchall()

    if not orders:
        await message.reply(get_text(user_lang, "no_active_orders"))
        return

    response = get_text(user_lang, "my_orders") + ":\n"
    for order in orders:
        response += f"\n#{order['id']} - {order['name_en']} - {order['status']} ({order['created_at']})"
    await message.reply(response)


@dp.message(F.text.in_(SUPPORT_BUTTONS))
async def handle_support(message: types.Message) -> None:
    await message.reply("Please contact @LinoxSupport for assistance.")


@dp.message(F.text.in_(list(SERVICE_BY_BUTTON.keys())))
async def handle_service_selection(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    service_id = SERVICE_BY_BUTTON[message.text]

    await state.update_data(current_service_id=service_id)
    await message.reply(get_text(user_lang, SERVICE_PROMPT_KEY[service_id]))
    await state.set_state(Form.order_details)


@dp.message(Form.order_details, F.text | F.photo)
async def process_order_details(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)

    if message.text:
        details = message.text
    elif message.photo:
        details = message.photo[-1].file_id
    else:
        await message.reply(get_text(user_lang, "invalid_input"))
        return

    await state.update_data(order_details=details)
    await message.reply(get_text(user_lang, "share_location_prompt"))
    await state.set_state(Form.share_location)


@dp.message(Form.share_location, F.location)
async def process_location(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    location = f"{message.location.latitude},{message.location.longitude}"

    await state.update_data(customer_location=location)
    await message.reply(get_text(user_lang, "payment_method_prompt"), reply_markup=get_payment_method_keyboard(user_lang))
    await state.set_state(Form.payment_method)


@dp.message(Form.share_location)
async def process_invalid_location(message: types.Message) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "share_location_prompt"))


@dp.message(Form.payment_method, F.text)
async def process_payment_method(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)

    if message.text == get_text(user_lang, "cash_on_delivery"):
        payment_method = "cash_on_delivery"
    elif message.text == get_text(user_lang, "bank_transfer"):
        payment_method = "bank_transfer"
        await message.reply(get_text(user_lang, "bank_details"))
    else:
        await message.reply(get_text(user_lang, "invalid_input"))
        return

    data = await state.get_data()
    try:
        order_details = data["order_details"]
        customer_location = data["customer_location"]
        service_id = int(data["current_service_id"])
    except (KeyError, TypeError, ValueError):
        await message.reply(get_text(user_lang, "invalid_input"), reply_markup=get_main_menu_keyboard(user_lang))
        await state.clear()
        return

    with get_db_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO orders (customer_id, service_id, status, details, customer_location, payment_method) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, service_id, "pending", order_details, customer_location, payment_method),
        )
        order_id = cursor.lastrowid
        service = conn.execute("SELECT name_en FROM services WHERE id = ?", (service_id,)).fetchone()
        conn.commit()

    service_name = service["name_en"] if service else str(service_id)
    await message.reply(get_text(user_lang, "order_received").format(order_id, 20, 30), reply_markup=get_main_menu_keyboard(user_lang))
    await notify_drivers(order_id, service_name, customer_location)
    await state.clear()


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(ADMIN_MENU_BUTTONS))
async def show_admin_menu(message: types.Message) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "admin_menu"), reply_markup=get_admin_menu_keyboard(user_lang))


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(VIEW_ORDERS_BUTTONS))
async def admin_view_orders(message: types.Message) -> None:
    user_lang = get_user_language(message.from_user.id)
    with get_db_connection() as conn:
        orders = conn.execute(
            "SELECT o.id, s.name_en, o.status, o.customer_id, o.driver_id, o.details, "
            "o.customer_location, o.total_amount, o.payment_method "
            "FROM orders o JOIN services s ON o.service_id = s.id WHERE o.status != ?",
            ("delivered",),
        ).fetchall()

        if not orders:
            await message.reply(get_text(user_lang, "no_active_orders"))
            return

        for order in orders:
            customer_info = conn.execute("SELECT phone_number FROM users WHERE id = ?", (order["customer_id"],)).fetchone()
            driver_info = None
            if order["driver_id"]:
                driver_info = conn.execute("SELECT phone_number FROM users WHERE id = ?", (order["driver_id"],)).fetchone()
            customer_name = customer_info["phone_number"] if customer_info and customer_info["phone_number"] else str(order["customer_id"])
            driver_name = driver_info["phone_number"] if driver_info and driver_info["phone_number"] else (str(order["driver_id"]) if order["driver_id"] else "N/A")
            await message.reply(
                get_text(user_lang, "order_details").format(
                    order["id"],
                    order["name_en"],
                    order["status"],
                    customer_name,
                    driver_name,
                    order["details"],
                    order["customer_location"],
                    order["total_amount"] if order["total_amount"] else "N/A",
                    order["payment_method"],
                )
            )


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(ADD_DRIVER_BUTTONS))
async def admin_add_driver_prompt(message: types.Message, state: FSMContext) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "enter_driver_id"))
    await state.set_state(Form.add_driver_id)


@dp.message(Form.add_driver_id, F.text)
async def admin_add_driver(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if user_id != ADMIN_TELEGRAM_ID:
        await state.clear()
        return

    try:
        driver_telegram_id = int(message.text.strip())
    except ValueError:
        await message.reply(get_text(user_lang, "invalid_input"), reply_markup=get_admin_menu_keyboard(user_lang))
        return

    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO users (id, role, language) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET role = excluded.role",
            (driver_telegram_id, "driver", user_lang),
        )
        conn.commit()

    await message.reply(get_text(user_lang, "driver_added").format(driver_telegram_id), reply_markup=get_admin_menu_keyboard(user_lang))
    await state.clear()


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(REMOVE_DRIVER_BUTTONS))
async def admin_remove_driver_prompt(message: types.Message, state: FSMContext) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "enter_driver_id"))
    await state.set_state(Form.remove_driver_id)


@dp.message(Form.remove_driver_id, F.text)
async def admin_remove_driver(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if user_id != ADMIN_TELEGRAM_ID:
        await state.clear()
        return

    try:
        driver_telegram_id = int(message.text.strip())
    except ValueError:
        await message.reply(get_text(user_lang, "invalid_input"), reply_markup=get_admin_menu_keyboard(user_lang))
        return

    with get_db_connection() as conn:
        conn.execute("DELETE FROM users WHERE id = ? AND role = ?", (driver_telegram_id, "driver"))
        conn.commit()

    await message.reply(get_text(user_lang, "driver_removed").format(driver_telegram_id), reply_markup=get_admin_menu_keyboard(user_lang))
    await state.clear()


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(ADD_PARTNER_BUTTONS))
async def admin_add_partner_prompt(message: types.Message, state: FSMContext) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "enter_partner_details"))
    await state.set_state(Form.add_partner_details)


@dp.message(Form.add_partner_details, F.text)
async def admin_add_partner(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if user_id != ADMIN_TELEGRAM_ID:
        await state.clear()
        return

    try:
        name, location, contact, service_id = [item.strip() for item in message.text.split(",", maxsplit=3)]
        service_id_int = int(service_id)
    except (ValueError, TypeError):
        await message.reply(get_text(user_lang, "invalid_input"), reply_markup=get_admin_menu_keyboard(user_lang))
        return

    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO partners (name, location, contact_info, service_id) VALUES (?, ?, ?, ?)",
            (name, location, contact, service_id_int),
        )
        conn.commit()

    await message.reply(get_text(user_lang, "partner_added").format(name), reply_markup=get_admin_menu_keyboard(user_lang))
    await state.clear()


@dp.message((F.from_user.id == ADMIN_TELEGRAM_ID) & F.text.in_(REMOVE_PARTNER_BUTTONS))
async def admin_remove_partner_prompt(message: types.Message, state: FSMContext) -> None:
    user_lang = get_user_language(message.from_user.id)
    await message.reply(get_text(user_lang, "enter_partner_id"))
    await state.set_state(Form.remove_partner_id)


@dp.message(Form.remove_partner_id, F.text)
async def admin_remove_partner(message: types.Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if user_id != ADMIN_TELEGRAM_ID:
        await state.clear()
        return

    try:
        partner_id = int(message.text.strip())
    except ValueError:
        await message.reply(get_text(user_lang, "invalid_input"), reply_markup=get_admin_menu_keyboard(user_lang))
        return

    with get_db_connection() as conn:
        conn.execute("DELETE FROM partners WHERE id = ?", (partner_id,))
        conn.commit()

    await message.reply(get_text(user_lang, "partner_removed").format(partner_id), reply_markup=get_admin_menu_keyboard(user_lang))
    await state.clear()


@dp.message(F.text.startswith(tuple(ACCEPT_ORDER_BUTTONS)))
async def handle_driver_accept_order(message: types.Message) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if get_user_role(user_id) != "driver":
        return

    order_id = extract_order_id(message.text)
    if not order_id:
        await message.reply(get_text(user_lang, "invalid_input"))
        return

    with get_db_connection() as conn:
        cursor = conn.execute(
            "UPDATE orders SET driver_id = ?, status = ? WHERE id = ? AND status = ?",
            (user_id, "accepted", order_id, "pending"),
        )
        conn.commit()
        order = conn.execute("SELECT customer_id FROM orders WHERE id = ?", (order_id,)).fetchone()

    if cursor.rowcount > 0:
        await message.reply(get_text(user_lang, "order_accepted").format(order_id), reply_markup=get_driver_order_keyboard(user_lang, order_id, "accepted"))
        if order:
            customer_lang = get_user_language(order["customer_id"])
            await bot.send_message(order["customer_id"], get_text(customer_lang, "order_accepted_driver").format(order_id))
    else:
        await message.reply(get_text(user_lang, "order_already_accepted"))


@dp.message(F.text.startswith(tuple(PICKED_UP_BUTTONS)))
async def handle_driver_picked_up(message: types.Message) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if get_user_role(user_id) != "driver":
        return

    order_id = extract_order_id(message.text)
    if not order_id:
        await message.reply(get_text(user_lang, "invalid_input"))
        return

    with get_db_connection() as conn:
        cursor = conn.execute(
            "UPDATE orders SET status = ? WHERE id = ? AND driver_id = ?",
            ("picked_up", order_id, user_id),
        )
        conn.commit()
        order = conn.execute("SELECT customer_id FROM orders WHERE id = ?", (order_id,)).fetchone()

    if cursor.rowcount > 0:
        await message.reply(get_text(user_lang, "order_picked_up_driver").format(order_id), reply_markup=get_driver_order_keyboard(user_lang, order_id, "picked_up"))
        if order:
            customer_lang = get_user_language(order["customer_id"])
            await bot.send_message(order["customer_id"], get_text(customer_lang, "order_picked_up_driver").format(order_id))
    else:
        await message.reply(get_text(user_lang, "order_not_found_or_not_assigned"))


@dp.message(F.text.startswith(tuple(DELIVERED_BUTTONS)))
async def handle_driver_delivered(message: types.Message) -> None:
    user_id = message.from_user.id
    user_lang = get_user_language(user_id)
    if get_user_role(user_id) != "driver":
        return

    order_id = extract_order_id(message.text)
    if not order_id:
        await message.reply(get_text(user_lang, "invalid_input"))
        return

    with get_db_connection() as conn:
        cursor = conn.execute(
            "UPDATE orders SET status = ? WHERE id = ? AND driver_id = ?",
            ("delivered", order_id, user_id),
        )
        conn.commit()
        order = conn.execute("SELECT customer_id FROM orders WHERE id = ?", (order_id,)).fetchone()

    if cursor.rowcount > 0:
        await message.reply(get_text(user_lang, "order_delivered_driver").format(order_id), reply_markup=get_main_menu_keyboard(user_lang))
        if order:
            customer_lang = get_user_language(order["customer_id"])
            await bot.send_message(order["customer_id"], get_text(customer_lang, "order_delivered_driver").format(order_id))
    else:
        await message.reply(get_text(user_lang, "order_not_found_or_not_assigned"))


async def main() -> None:
    init_db()
    insert_initial_services()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
