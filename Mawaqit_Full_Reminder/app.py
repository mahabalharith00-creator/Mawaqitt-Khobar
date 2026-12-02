from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from html import escape
import re
import base64
import requests
import streamlit as st
import streamlit.components.v1 as components
import json
st.set_page_config(page_title='مواقيت الصلاة في الخبر', page_icon="🕌", layout="centered")
if "language" not in st.session_state:
    stored = st.query_params.get("lang", "ar")
    st.session_state.language = stored if stored in ["ar", "en"] else "ar"
lang = st.sidebar.selectbox("اللغة / Language", ["ar", "en"], format_func=lambda value: "العربية" if value == "ar" else "English", key="language")
st.query_params["lang"] = lang
TRANSLATIONS = {'مواقيت الصلاة في الخبر': 'Khobar Prayer Times', '☾ مواقيت الصلاة في الخبر': 'Khobar Prayer Times', 'القائمة': 'Menu', 'مواقيت الصلاة': 'Prayer times', 'عن التطبيق': 'About', 'طريقة الاستخدام': 'How to use', 'الموقع: الخبر، المملكة العربية السعودية': 'Location: Al Khobar, Saudi Arabia', 'طريقة الحساب • أم القرى': 'Calculation • Umm Al-Qura', 'عن مواقيت الصلاة في الخبر': 'About Khobar Prayer Times', 'برنامج ببايثون يعرض مواقيت الصلاة حسب التاريخ المختار باستخدام خدمة AlAdhan وإحداثيات تقريبية لوسط الخبر.': 'A Python application displaying prayer times for a selected date using AlAdhan and approximate central Khobar coordinates.', 'تُعرض النتائج بتوقيت السعودية وفق طريقة أم القرى. قد تختلف دقائق عن التقويم المحلي.': 'Times use Saudi Arabia time and the Umm Al-Qura method. Minutes may differ from local calendars.', 'صورة الواجهة تصور فني مولّد بالذكاء الاصطناعي لمشهد ساحلي ومسجد.': 'Header photograph • Al Khobar Water Tower on the Corniche.', 'مصدر البيانات وطريقة الحساب': 'Data source and calculation', 'اختر التاريخ من التقويم أو استخدم أزرار التنقل بين الأيام. اضغط «اليوم» للعودة إلى التاريخ الحالي، أو «تحديث» لإعادة جلب البيانات. يمكنك تنزيل مواقيت اليوم المختار.': "Choose a date or use the day navigation buttons. Today returns to the current date. Refresh reloads the data. Download exports the selected day's times.", 'التاريخ': 'Date', '‹ اليوم السابق': '‹ Previous day', '◉ اليوم': 'Today', 'اليوم التالي ›': 'Next day ›', '↻ تحديث': 'Refresh', 'جارٍ تحميل المواقيت…': 'Loading prayer times…', 'اكتملت مواقيت اليوم. اختر اليوم التالي لعرض مواقيته.': "Today's prayer times have passed. Select the next day to view its times.", '↓ تنزيل المواقيت': 'Download times', 'بتوقيت السعودية • المصدر AlAdhan • طريقة أم القرى': 'Saudi Arabia time • AlAdhan • Umm Al-Qura', 'تعذر تحميل المواقيت. تحقّق من الإنترنت واضغط «تحديث».': 'Unable to load times. Check your connection and select Refresh.', 'الفجر': 'Fajr', 'الشروق': 'Sunrise', 'الظهر': 'Dhuhr', 'العصر': 'Asr', 'المغرب': 'Maghrib', 'العشاء': 'Isha', 'الصلاة القادمة': 'Next prayer'}
TRANSLATIONS.update({
    "الرئيسية": "Home",
    "العودة إلى الرئيسية": "Back to Home",
    "اتجاه القبلة": "Qibla direction",
    "القبلة": "Qibla",
    "الإعدادات": "Settings",
    "السابق": "Previous",
    "اليوم": "Today",
    "التالي": "Next",
    "إعادة المحاولة": "Try again",
    "تعذّر تحميل المواقيت. تحقّق من اتصالك بالإنترنت ثم اضغط «إعادة المحاولة».": "Unable to load prayer times. Check your connection, then select Try again.",
    "لم تُحمّل كل المواقيت اللازمة للصلاة القادمة.": "Some of the times needed to show the next prayer could not be loaded.",
    "اختر التاريخ من التقويم، أو استخدم «السابق» و«التالي». اضغط «اليوم» للرجوع إلى تاريخ اليوم. يمكنك تنزيل مواقيت اليوم المعروض.": "Choose a date in the calendar or use Previous and Next. Select Today to return to the current date. You can download the times for the displayed day.",
    "القادمة": "Next",
})
def t(text):
    return TRANSLATIONS.get(text, text) if lang == "en" else text


font_rules = ""
for font_name in ["Tajawal", "Inter"]:
    font_file = Path(__file__).parent / "assets" / "fonts" / (font_name + ".ttf")
    if font_file.exists():
        encoded_font = base64.b64encode(font_file.read_bytes()).decode()
        font_rules += "@font-face{font-family:'" + font_name + "';src:url(data:font/ttf;base64," + encoded_font + ") format('truetype');font-display:swap;}"
st.markdown("<style>" + font_rules + "</style>", unsafe_allow_html=True)
st.markdown("""<style>
.stApp, .stApp input, .stApp button {font-family:"Tajawal","Inter",Tahoma,Arial,sans-serif;}
.stApp {background:#f4f5f8;color:#172b43;}
[data-testid="stMainBlockContainer"] {direction:DIRECTION;max-width:1100px;padding-top:2rem;}
h1,h2,h3,p,label {text-align:ALIGN;}
[data-testid="stHeader"] {background:#f4f5f8;color:#17344f;}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) button,
button:is([data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) {
    min-width:44px;min-height:44px;border:1px solid #c8a867;border-radius:10px;
    background:#e5d7b7;color:#10263e;position:relative;
}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) button > *,
button:is([data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) > * {
    opacity:0;
}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) button::after,
button:is([data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"])::after {
    content:"";position:absolute;top:50%;left:50%;width:18px;height:2px;
    transform:translate(-50%,-50%);background:currentColor;
    box-shadow:0 -6px currentColor,0 6px currentColor;pointer-events:none;
}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]) button:focus-visible,
button:is([data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]):focus-visible {
    outline:2px solid #9a6d31;outline-offset:2px;
}
[data-testid="stSidebar"] {background:#10263e;color:white;direction:DIRECTION;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] label p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#f5f7fa;}
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] .stSelectbox [role="group"] {
    background:#fff; color:#10263e; border-color:#c8a867;
}
[data-testid="stSidebar"] .stSelectbox [role="combobox"],
[data-testid="stSidebar"] .stSelectbox button,
[data-testid="stSidebar"] .stSelectbox svg {color:#10263e;}
[role="listbox"][aria-label="اللغة / Language"],
[data-baseweb="popover"] [role="listbox"] {background:#fff; color:#10263e;}
[role="listbox"][aria-label="اللغة / Language"] [role="option"],
[data-baseweb="popover"] [role="option"] {color:#10263e;}
[role="listbox"][aria-label="اللغة / Language"] [role="option"]:is(:hover,[aria-selected="true"]),
[data-baseweb="popover"] [role="option"]:is(:hover,[aria-selected="true"]) {background:#f2e8d4;}
.stButton>button, .stDownloadButton>button {border-radius:12px;min-height:46px;border:1px solid #c8a867;}
.stButton>button[kind="primary"] {background:#17344f;color:white;}
[data-testid="stDateInput"] input {background:white;color:#172b43;}
.hero {background:linear-gradient(100deg,#10263ef2,#10263e55),url('data:image/png;base64,BANNER');
background-size:cover;background-position:center;border-radius:24px;padding:50px 35px;margin-bottom:24px;color:white;}
.hero h1 {font-size:42px;color:white;margin:0;}
html.mawaqit-dark [data-testid="stMainBlockContainer"] .hero h1 {color:white;}
.hero p {color:#e5d7b7;margin:8px 0;}
.cards {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:20px 0;}
.card {background:#eee1c8;border:1px solid #dbc8a4;border-radius:20px;padding:24px;box-shadow:0 6px 20px #10263e08;}
.symbol {color:#c8a867;background:#17344f;width:56px;height:56px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:30px;}
.symbol svg {width:32px;height:32px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;}
.stButton>button,.stDownloadButton>button,.stLinkButton>a {background:#e5d7b7;color:#17344f;}
:is(.stButton>button,.stDownloadButton>button,.stLinkButton>a) p {color:inherit;}
html.mawaqit-dark .stApp {background:#0b1c2e;color:#f4e9d6;}
html.mawaqit-dark [data-testid="stHeader"] {background:#0b1c2e;color:#f4e9d6;}
html.mawaqit-dark [data-testid="stMainBlockContainer"] :is(h1,h2,h3,label,[data-testid="stCaptionContainer"] p),
html.mawaqit-dark [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"]:not(button *,a *) > p {
    color:#f4e9d6;
}
html.mawaqit-dark .card {background:#17344f;border-color:#c8a86766;}
html.mawaqit-dark .card.upcoming {background:#eee1c8;border-color:#c8a867;}
html.mawaqit-dark .card :is(.name,.clock) {color:#f4e9d6;}
.name {font-size:18px;margin:10px 0;color:#536477;}
.clock {font-size:32px;font-weight:700;color:#132f4b;direction:ltr;text-align:ALIGN;}
@media(max-width:650px){.cards{grid-template-columns:repeat(2,minmax(0,1fr));}.hero{padding:16px 18px;margin-bottom:8px;}.hero h1{font-size:24px;}.hero p{font-size:14px;margin:4px 0 0;}.clock{font-size:25px;}}

.stButton>button,.stDownloadButton>button {box-shadow:0 4px 0 #b9a57c,0 8px 16px #10263e12;transition:transform .18s,background .18s,box-shadow .18s;font-weight:700;}
.stButton>button:hover,.stDownloadButton>button:hover {background:#17344f;color:#f0e3c8;border-color:#c8a867;transform:translateY(-2px);}
.stButton>button:active {transform:translateY(2px);box-shadow:0 1px 0 #b9a57c;}
.card{transition:transform .2s,box-shadow .2s;}
.card:hover{transform:translateY(-4px);box-shadow:0 14px 28px #10263e18;}
.symbol{box-shadow:inset 0 1px 1px #ffffff40,0 5px 0 #0b1b2d,0 8px 14px #10263e25;}
[data-testid="stSidebar"] [data-testid="stButton"] button {
    justify-content:flex-start; padding-inline:16px; background:#183651;
    color:#f5f7fa; border-color:#ffffff40; box-shadow:none;
}
[data-testid="stSidebar"] [data-testid="stButton"] button p {color:inherit;}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover,
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] {
    background:#e5d7b7; color:#10263e; border-color:#c8a867;
}
.st-key-mobile_nav{display:none;}
@media(max-width:650px){[data-testid="stMainBlockContainer"]{padding-bottom:110px;}.st-key-mobile_nav{display:block;position:fixed;bottom:12px;left:3%;width:94%;z-index:999;background:#10263e;padding:12px;border-radius:20px;box-shadow:0 5px 25px #0004;}.st-key-mobile_nav [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;}.st-key-mobile_nav [data-testid="stColumn"]{min-width:0!important;width:33%!important;}.st-key-mobile_nav button{font-size:13px;padding:8px;}}
.card.upcoming {border:2px solid #ae874b;background:#193650;}
.card.upcoming .name {color:#faf1e2;}
.card .name {display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;}
.card .next-badge {font-size:12px;font-weight:700;white-space:nowrap;border:1px solid currentColor;border-radius:10px;padding:0 6px;}
html.mawaqit-dark .card .symbol {box-shadow:inset 0 0 0 1px #8497a8,0 5px 0 #0b1b2d,0 8px 14px #10263e25;}
.st-key-mobile_nav button[kind="primary"] {background:#f2e8d4;color:#10263e;border:2px solid #c8a867;}
.st-key-mobile_nav button[kind="secondary"] {background:#193650;color:#f4e9d6;border-color:#8497a8;box-shadow:none;}
@media(max-width:650px){
    .st-key-desktop_back{display:none;}
    .st-key-date_navigation [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;gap:6px;}
    .st-key-date_navigation [data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important;width:auto!important;}
    .st-key-date_navigation button{padding:6px;min-height:44px;}
}
@media (prefers-reduced-motion:reduce){.card,.stButton>button,.stDownloadButton>button{transition:none;}}
.card.upcoming .clock {color:#f3d69b;}
.card.upcoming .symbol {box-shadow:inset 0 0 0 1px #c8a86799,0 5px 0 #0b1b2d,0 8px 14px #10263e25;}
html.mawaqit-dark .card.upcoming :is(.name,.clock) {color:#14283e;}
</style>""".replace("DIRECTION", "rtl" if lang == "ar" else "ltr").replace("ALIGN", "right" if lang == "ar" else "left").replace("BANNER", base64.b64encode((Path(__file__).parent / "assets/banner.png").read_bytes()).decode()), unsafe_allow_html=True)
PRAYERS = {"Fajr": "الفجر", "Dhuhr": "الظهر", "Asr": "العصر", "Maghrib": "المغرب", "Isha": "العشاء"}

@st.cache_data(ttl=3600, show_spinner=False)
def get_times(day):
    response = requests.get(
        f"https://api.aladhan.com/v1/timings/{day:%d-%m-%Y}",
        params={"latitude": 26.2172, "longitude": 50.1971, "method": 4,
                "school": 0, "timezonestring": "Asia/Riyadh"}, timeout=20)
    response.raise_for_status()
    payload = response.json()
    if payload.get("code") != 200:
        raise ValueError("تعذر الحصول على المواقيت من المصدر")
    timings = payload["data"]["timings"]
    for key in [*PRAYERS, "Sunrise"]:
        if not re.fullmatch(r"\d{2}:\d{2}", timings.get(key, "")):
            raise ValueError("صيغة المواقيت المستلمة غير صالحة")
        datetime.strptime(timings[key], "%H:%M")
    return {"timings": timings, "date": payload["data"].get("date", {})}

def display_time(value):
    hour, minute = map(int, value.split(":"))
    return f"{hour % 12 or 12}:{minute:02d} {('ص' if hour < 12 else 'م') if lang == 'ar' else ('AM' if hour < 12 else 'PM')}"


HOME = "مواقيت الصلاة"
QIBLA = "اتجاه القبلة"
SETTINGS = "الإعدادات"
PAGES = {HOME: "الرئيسية", QIBLA: "القبلة", SETTINGS: SETTINGS,
         "عن التطبيق": "عن التطبيق", "طريقة الاستخدام": "طريقة الاستخدام"}


def navigate(target):
    st.session_state.page = target


page = st.session_state.get("page", HOME)
with st.sidebar:
    st.title(t("مواقيت الصلاة في الخبر"))
    st.caption(t("القائمة"))
    for target, label in PAGES.items():
        st.button(t(label), on_click=navigate, args=(target,), key="menu_" + target,
                  use_container_width=True, type="primary" if page == target else "secondary")
    st.divider()
    st.caption(t("الموقع: الخبر، المملكة العربية السعودية"))
    st.caption(t("طريقة الحساب • أم القرى"))

with st.container(key="mobile_nav"):
    for column, target in zip(st.columns(3), [HOME, QIBLA, SETTINGS]):
        column.button(t(PAGES[target]), on_click=navigate, args=(target,), key="mobile_" + target,
                      use_container_width=True, type="primary" if page == target else "secondary")

if page != HOME:
    with st.container(key="desktop_back"):
        st.button(t("العودة إلى الرئيسية"), on_click=navigate, args=(HOME,), key="return_home")

def show_hero():
    st.markdown(f'<div class="hero"><h1>{t("مواقيت الصلاة في الخبر")}</h1><p>{t("الموقع: الخبر، المملكة العربية السعودية")}</p></div>', unsafe_allow_html=True)

def prayer_page():
    today = datetime.now(ZoneInfo("Asia/Riyadh")).date()
    minimum = datetime(1900, 1, 1).date()
    maximum = datetime(2100, 12, 31).date()
    if "day" not in st.session_state:
        st.session_state.day = today
    
    def move_day(offset):
        st.session_state.day = max(minimum, min(maximum, st.session_state.day + timedelta(days=offset)))
    
    def reset_day():
        st.session_state.day = today
    
    st.date_input(t('التاريخ'), key="day", min_value=minimum, max_value=maximum, format="DD/MM/YYYY")
    with st.container(key="date_navigation"):
        previous, current, following = st.columns(3)
        previous.button(t("السابق"), on_click=move_day, args=(-1,), use_container_width=True)
        current.button(t("اليوم"), on_click=reset_day, use_container_width=True, type="primary")
        following.button(t("التالي"), on_click=move_day, args=(1,), use_container_width=True)
    selected = st.session_state.day
    try:
        with st.spinner(t('جارٍ تحميل المواقيت…')):
            selected_data = get_times(selected)
            timings = selected_data["timings"]
        st.subheader(selected.strftime("%d / %m / %Y"))
        weekday = ["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"][selected.weekday()] if lang == "ar" else selected.strftime("%A")
        hijri = selected_data["date"].get("hijri", {})
        month = hijri.get("month", {}).get("ar" if lang == "ar" else "en", "")
        st.caption(f"{weekday} • {hijri.get('day', '')} {month} {hijri.get('year', '')}")
        symbols = {'Fajr': '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M7 17a8 8 0 0 0 10-10 8 8 0 1 1-10 10Z"/><path d="m5 4 1 2 2 1-2 1-1 2-1-2-2-1 2-1Z"/></svg>', 'Sunrise': '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 19h28M8 17a8 8 0 0 1 16 0M16 2v6m-10 0 4 4m16-4-4 4M16 13V9m-3 3 3-3 3 3"/></svg>', 'Dhuhr': '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="7"/><path d="M16 2v4m0 20v4M2 16h4m20 0h4M6 6l3 3m14 14 3 3M6 26l3-3M23 9l3-3"/></svg>', 'Asr': '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M12 1v3M1 12h3m17 0h3M4 4l3 3m10 10 3 3M3 28h26M18 24l6-8 5 8"/></svg>', 'Maghrib': '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 23h28M8 21a8 8 0 0 1 16 0M16 2v10m-3-3 3 3 3-3M5 13l4 3m18-3-4 3"/></svg>', 'Isha': '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M19 3a11 11 0 1 0 10 16A11 11 0 0 1 19 3Z"/><path d="m25 3 1 3 3 1-3 1-1 3-1-3-3-1 3-1Z"/></svg>'}
        entries = {"Fajr":"الفجر", "Sunrise":"الشروق", **{k:v for k,v in PRAYERS.items() if k != "Fajr"}}
        upcoming = None
        if not today_unavailable:
            upcoming = next((prayer for prayer in schedule if prayer["at"] > now.isoformat(timespec="seconds")), None)
        cards = []
        for key, name in entries.items():
            is_upcoming = upcoming is not None and upcoming["key"] == key and upcoming["day"] == selected.isoformat()
            card_class = "card upcoming" if is_upcoming else "card"
            badge_visibility = "" if is_upcoming else " hidden"
            cards.append(
                f'<div class="{card_class}" data-prayer="{key}" data-day="{selected.isoformat()}">'
                f'<div class="symbol">{symbols[key]}</div><div class="name">{t(name)}'
                f'<span class="next-badge"{badge_visibility}>{t("القادمة")}</span></div>'
                f'<div class="clock"><bdi dir="ltr">{escape(display_time(timings[key]))}</bdi></div></div>'
            )
        cards = "".join(cards)
        st.markdown(f'<div class="cards">{cards}</div>', unsafe_allow_html=True)
        content = ("الصلاة,الوقت\n" if lang == "ar" else "Prayer,Time\n") + "\n".join(f"{t(name)},{timings[key]}" for key,name in entries.items())
        st.download_button(t('↓ تنزيل المواقيت'), content.encode("utf-8-sig"), file_name=f"Khobar-{selected}.csv", mime="text/csv")
        st.caption(t('بتوقيت السعودية • المصدر AlAdhan • طريقة أم القرى'))
    
    
    except (requests.RequestException, ValueError, KeyError, TypeError):
        st.error(t("تعذّر تحميل المواقيت. تحقّق من اتصالك بالإنترنت ثم اضغط «إعادة المحاولة»."))
        st.button(t("إعادة المحاولة"), on_click=get_times.clear, key="retry_times")
    else:
        if schedule_incomplete:
            st.warning(t("لم تُحمّل كل المواقيت اللازمة للصلاة القادمة."))
            st.button(t("إعادة المحاولة"), on_click=get_times.clear, key="retry_times")

schedule = []
schedule_incomplete = False
today_unavailable = False
now = datetime.now(ZoneInfo("Asia/Riyadh"))
if page == HOME:
    today = now.date()
    for day in (today, today + timedelta(days=1)):
        try:
            times = get_times(day)["timings"]
        except (requests.RequestException, ValueError, KeyError, TypeError):
            schedule_incomplete = True
            today_unavailable = today_unavailable or day == today
            continue
        for key, name in PRAYERS.items():
            schedule.append({
                "key": key, "name": t(name), "time": display_time(times[key]),
                "day": day.isoformat(), "at": f"{day.isoformat()}T{times[key]}:00+03:00",
            })
    schedule.sort(key=lambda prayer: prayer["at"])

assets = Path(__file__).parent / "assets"
recording_path = assets / "salawat.mp3"
recording_url = ""
if page in (HOME, SETTINGS) and recording_path.is_file():
    recording_url = "data:audio/mpeg;base64," + base64.b64encode(recording_path.read_bytes()).decode("ascii")

# HTML contains Arabic literals, so explicitly decode the file on every platform.
template = (assets / "interactive.html").read_text(encoding="utf-8")
payload = {"lang": lang, "view": {HOME: "home", QIBLA: "qibla", SETTINGS: "settings"}.get(page, "info"),
           "schedule": schedule, "unavailableDay": now.date().isoformat() if today_unavailable else None,
           "scheduleIncomplete": schedule_incomplete, "recording": recording_url}
if page != HOME:
    show_hero()

if page == "عن التطبيق":
    st.subheader(t('عن مواقيت الصلاة في الخبر'))
    st.write(t('برنامج ببايثون يعرض مواقيت الصلاة حسب التاريخ المختار باستخدام خدمة AlAdhan وإحداثيات تقريبية لوسط الخبر.'))
    st.write(t('تُعرض النتائج بتوقيت السعودية وفق طريقة أم القرى. قد تختلف دقائق عن التقويم المحلي.'))
    st.caption("صورة الواجهة تركيب فني لمعالم الخبر بالذكاء الاصطناعي" if lang == "ar" else "Header image is an AI-generated artistic montage of Al Khobar landmarks")
    st.link_button(t('مصدر البيانات وطريقة الحساب'), "https://aladhan.com/calculation-methods")

if page == "طريقة الاستخدام":
    st.subheader(t("طريقة الاستخدام"))
    st.write(t("اختر التاريخ من التقويم، أو استخدم «السابق» و«التالي». اضغط «اليوم» للرجوع إلى تاريخ اليوم. يمكنك تنزيل مواقيت اليوم المعروض."))

components.html(template.replace("__FONT_CSS__", font_rules).replace("__PAYLOAD__", json.dumps(payload)),
                height={HOME: 350, QIBLA: 620, SETTINGS: 685}.get(page, 0), scrolling=page in (HOME, QIBLA, SETTINGS))

if page == HOME:
    show_hero()
    prayer_page()
