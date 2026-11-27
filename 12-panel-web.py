# -*- coding: utf-8 -*-
"""پنل وب ساده‌ی /panel (محافظت با ADMIN_PANEL_KEY) + APIهای stats/userbot/users.
PANEL_HTML همین‌جاست؛ اگر کلید پنل کار نمی‌کند panel_authorized را ببینید.
Simple web admin panel (/panel, ADMIN_PANEL_KEY) + its JSON APIs."""

from flask import Response, jsonify, request
import hmac
import re
import time
from bot_core_config import ADMIN_PANEL_KEY, ONLINE_WINDOW_SEC
from bot_core_app import app
from bot_core_db import db


# ═════════════════════════════ Simple web admin panel (/panel) ═════════════════════════════
# Protected by the ADMIN_PANEL_KEY environment variable (entered once in the page, kept in the browser tab only).
_panel_fail = {}


def panel_authorized():
    if not ADMIN_PANEL_KEY:
        return False
    ip = (request.headers.get("X-Forwarded-For", request.remote_addr or "") or "").split(",")[0].strip()
    fails, until = _panel_fail.get(ip, (0, 0))
    if until > time.time():
        return False
    key = request.headers.get("X-Panel-Key", "")
    if key and hmac.compare_digest(key.encode("utf-8"), ADMIN_PANEL_KEY.encode("utf-8")):
        _panel_fail.pop(ip, None)
        return True
    fails += 1
    _panel_fail[ip] = (fails, time.time() + 60 if fails >= 5 else 0)      # 5 wrong keys -> 1 minute lock
    return False


PANEL_HTML = """<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>پنل مدیریت</title>
<style>
:root{--bg:#0f1720;--card:#17212d;--tx:#e8eef5;--mu:#8da0b3;--ac:#3b9cff;--ok:#2ecc71;--wa:#f5a623;--bd:#243244}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.6 system-ui,Tahoma,sans-serif;padding:14px;max-width:980px;margin:auto}
h1{font-size:18px;margin:6px 0 12px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px}.k{color:var(--mu);font-size:12px}.v{font-size:24px;font-weight:700}
.on .v{color:var(--ok)}table{width:100%;border-collapse:collapse;margin-top:6px}th,td{padding:7px 6px;border-bottom:1px solid var(--bd);text-align:right;font-size:13px;white-space:nowrap}
th{color:var(--mu);font-weight:500}.wrap{overflow-x:auto}input,button{font:inherit;border-radius:10px;border:1px solid var(--bd);background:var(--card);color:var(--tx);padding:9px 12px}
button{background:var(--ac);border:0;cursor:pointer}.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ok);margin-left:6px}
.dot.off{background:#566}.sec{margin-top:18px}.bar{display:flex;gap:8px;margin:8px 0}.bar input{flex:1}.mu{color:var(--mu)}code{direction:ltr;unicode-bidi:embed}
</style></head><body>
<div id="login"><h1>🛡 پنل مدیریت</h1><div class="bar"><input id="key" type="password" placeholder="کلید پنل (ADMIN_PANEL_KEY)"><button onclick="go()">ورود</button></div><div id="err" class="mu"></div></div>
<div id="app" style="display:none">
<h1>🛡 پنل مدیریت <span class="mu" id="upd"></span></h1>
<div class="grid" id="cards"></div>
<div class="sec"><b>🟢 آنلاین‌ها</b> <span class="mu">(فعالیت در ۵ دقیقه‌ی اخیر)</span><div class="wrap"><table id="online"></table></div></div>
<div class="sec"><b>👥 کاربران</b><div class="bar"><input id="q" placeholder="جست‌وجو: نام، یوزرنیم یا آیدی" oninput="loadUsers(true)"></div><div class="wrap"><table id="users"></table></div>
<div class="bar"><button onclick="more()">بیشتر</button></div></div>
<div class="sec"><b>🎯 پایش واکنش پست‌ها</b><div class="wrap"><table id="posts"></table></div></div>
<div class="sec card" id="ub"><b>🤖 حساب کمکی (خواندن لحظه‌ای ریکشن‌ها)</b>
<div id="ubst" class="mu" style="margin:6px 0">…</div>
<div id="ubnone" style="display:none" class="mu">برای فعال‌سازی، متغیرهای TG_API_ID و TG_API_HASH را در سرویس تنظیم کنید و telethon نصب باشد.</div>
<div id="ubout" style="display:none">
<div class="bar"><input id="ubphone" dir="ltr" placeholder="+98912xxxxxxx"><button onclick="ubSend()">ارسال کد</button></div>
<div class="bar"><input id="ubcode" dir="ltr" placeholder="کد تلگرام"><input id="ubpw1" type="password" dir="ltr" placeholder="رمز دو مرحله‌ای (اگر دارید)"><button onclick="ubSign()">ورود</button></div>
<div class="bar"><button onclick="ubQr()" style="background:#566">ورود با QR</button></div>
<div id="ubqr" style="display:none;background:#fff;padding:8px;border-radius:10px;width:fit-content;max-width:100%"></div>
<div class="bar" id="ubqrpw" style="display:none"><input id="ubpw2" type="password" dir="ltr" placeholder="رمز دو مرحله‌ای"><button onclick="ubQrPw()">تأیید</button></div>
<div class="mu">QR: در تلگرام گوشی حساب کمکی: Settings › Devices › Link Desktop Device و اسکن کنید.</div>
</div>
<div id="ubin" style="display:none"><div class="bar"><button id="ubtog" onclick="ubToggle()"></button><button onclick="ubLogout()" style="background:#a33">خروج از حساب</button></div></div>
<div id="ubmsg" class="mu"></div></div>
</div>
<script>
let KEY=sessionStorage.getItem('pk')||'',skip=0,timer=null;
const $=id=>document.getElementById(id),n=x=>Number(x||0).toLocaleString('en');
const ago=t=>{if(!t)return'—';const d=Math.max(0,Date.now()/1000-t);return d<60?Math.round(d)+' ثانیه':d<3600?Math.round(d/60)+' دقیقه':d<86400?Math.round(d/3600)+' ساعت':Math.round(d/86400)+' روز'};
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function api(path,body){const r=await fetch(path,{method:'POST',headers:{'X-Panel-Key':KEY,'Content-Type':'application/json'},body:JSON.stringify(body||{})});if(r.status===401)throw new Error('auth');return r.json();}
async function go(){KEY=$('key').value.trim();try{await refresh();sessionStorage.setItem('pk',KEY);$('login').style.display='none';$('app').style.display='block';clearInterval(timer);timer=setInterval(refresh,10000);loadUsers(true)}catch(e){$('err').textContent='کلید اشتباه است یا موقتاً قفل شده.'}}
function row(u){return `<tr><td><span class="dot ${u.online?'':'off'}"></span>${esc(u.name)||'—'}</td><td>${u.username?'@'+esc(u.username):'—'}</td><td><code>${u.id}</code></td><td>${n(u.points)}</td><td>${n(u.done)}</td><td>${ago(u.last_seen)}</td><td>${esc(u.last_action||'')}</td></tr>`}
const head='<tr><th>نام</th><th>یوزرنیم</th><th>آیدی</th><th>استارز</th><th>تسک</th><th>آخرین فعالیت</th><th>عمل</th></tr>';
async function refresh(){const d=await api('/api/panel/stats');const c=d.cards;
$('cards').innerHTML=[['🟢 آنلاین الان',c.online_now,'on'],['آنلاین ۱ ساعت',c.online_1h],['فعال ۲۴ ساعت',c.active_24h],['کل کاربران',c.users],['جدید ۲۴ ساعت',c.new_24h],['جدید ۷ روز',c.new_7d],['مسدود',c.banned],['سفارش فعال',c.active_campaigns],['تسک در انتظار',c.pending],['ریکشن در انتظار',c.count_pending],['تسک پرداخت‌شده',c.paid],['مجموع استارز کاربران',c.points]].map(x=>`<div class="card ${x[2]||''}"><div class="k">${x[0]}</div><div class="v">${n(x[1])}</div></div>`).join('');
$('online').innerHTML=head+d.online.map(row).join('')||'<tr><td>—</td></tr>';
$('posts').innerHTML='<tr><th>پست</th><th>تعداد کل</th><th>آخرین آپدیت</th><th>ایموجی ربات</th><th>وضعیت</th></tr>'+d.posts.map(p=>`<tr><td><code>${esc(p.post)}</code></td><td>${n(p.total)}</td><td>${ago(p.updated_at)}</td><td>${esc(p.bot_emoji||'—')}</td><td>${p.nudge_ok===false?'⚠️ '+esc(p.nudge_err||''):'✅'}</td></tr>`).join('');
$('upd').textContent='· بروزرسانی خودکار هر ۱۰ ثانیه';ubStatus().catch(()=>{})}
async function loadUsers(reset){if(reset)skip=0;const d=await api('/api/panel/users',{q:$('q').value,skip:skip});$('users').innerHTML=(reset?head:$('users').innerHTML)+d.users.map(row).join('')}
function more(){skip+=30;loadUsers(false)}
let ubQrTimer=null,ubEn=false;
async function ub(op,extra){try{const r=await fetch('/api/panel/userbot',{method:'POST',headers:{'X-Panel-Key':KEY,'Content-Type':'application/json'},body:JSON.stringify(Object.assign({op:op},extra||{}))});
if(r.status===401)return{ok:false,error:'کلید پنل نامعتبر است'};const t=await r.text();try{return JSON.parse(t)}catch(e){return{ok:false,error:'پاسخ نامعتبر از سرور (کد '+r.status+'). احتمالاً سرور مهلت را تمام کرد.'}}}catch(e){return{ok:false,error:'ارتباط با سرور قطع شد'}}}
async function ubRun(op,extra){let d=await ub(op,extra);if(!d.job)return d;const id=d.job;for(let i=0;i<70;i++){await new Promise(r=>setTimeout(r,1200));d=await ub('job',{id:id});if(!d.running)return d}return{ok:false,error:'مهلت تمام شد'}}
function ubMsg(t){$('ubmsg').textContent=t||''}
async function ubStatus(){const d=await ub('status');const ok=d.configured&&d.libs;
$('ubnone').style.display=ok?'none':'block';$('ubout').style.display=ok&&!d.logged_in?'block':'none';$('ubin').style.display=ok&&d.logged_in?'block':'none';
ubEn=d.enabled;$('ubtog').textContent=d.enabled?'⏹ غیرفعال کردن':'▶️ فعال کردن';
let t=!ok?'تنظیم نشده':(!d.logged_in?'وارد نشده':(d.invalid?'⚠️ نشست نامعتبر؛ دوباره وارد شوید':(d.enabled?(d.healthy?'🟢 فعال و سالم':'🟡 فعال، در حال اتصال'):'⚪ خاموش')));
if(d.user)t+=' · '+esc(d.user.name)+(d.user.username?' @'+esc(d.user.username):'')+(d.phone?' · '+esc(d.phone):'');
if(d.enabled)t+=' · آخرین خواندن: '+ago(d.last_ok)+' · پست‌های خوانده‌شده: '+n(d.polled);
if(d.floods_1h)t+=' · ⚠️ محدودیت تلگرام در ساعت اخیر: '+d.floods_1h;
if(d.last_error)t+=' · '+esc(d.last_error);$('ubst').innerHTML=t}
async function ubSend(){ubMsg('در حال ارسال کد…');const d=await ubRun('send_code',{phone:$('ubphone').value});ubMsg(d.ok?'کد به تلگرام حساب کمکی ارسال شد.':(d.error||'خطا'))}
async function ubSign(){ubMsg('…');const d=await ubRun('sign_in',{code:$('ubcode').value,password:$('ubpw1').value});
if(d.need_password)ubMsg(d.error||'رمز تأیید دو مرحله‌ای را وارد کنید و دوباره «ورود» بزنید.');else if(d.ok){ubMsg('وارد شد. برای شروع «فعال کردن» را بزنید.');ubStatus()}else ubMsg(d.error||'خطا')}
async function ubQr(){ubMsg('در حال ساخت QR…');const d=await ubRun('qr_start');ubMsg('');if(!d.ok){ubMsg(d.error||'خطا');return}ubShowQr(d);clearInterval(ubQrTimer);ubQrTimer=setInterval(ubQrPoll,3000)}
function ubShowQr(d){const b=$('ubqr');b.style.display='block';b.innerHTML=d.svg?d.svg:'<code style="color:#000;word-break:break-all">'+esc(d.url)+'</code>'}
async function ubQrPoll(pw){const d=await ub('qr_poll',{password:pw||''});
if(d.pending){ubShowQr(d);return}
if(d.need_password){$('ubqrpw').style.display='flex';ubMsg(d.error||'رمز تأیید دو مرحله‌ای را وارد کنید.');return}
clearInterval(ubQrTimer);$('ubqr').style.display='none';$('ubqrpw').style.display='none';
if(d.ok){ubMsg('وارد شد. برای شروع «فعال کردن» را بزنید.');ubStatus()}else ubMsg(d.error||'QR منقضی شد؛ دوباره بزنید.')}
function ubQrPw(){ubQrPoll($('ubpw2').value)}
async function ubToggle(){const d=await ub('toggle',{enabled:!ubEn});ubMsg(d.ok?'':(d.error||'خطا'));ubStatus()}
async function ubLogout(){if(!confirm('از حساب کمکی خارج شوید؟'))return;await ubRun('logout');ubStatus()}
if(KEY){$('key').value=KEY;go()}
</script></body></html>"""


@app.get("/panel")
def panel_page():
    if not ADMIN_PANEL_KEY:
        return Response("Set the ADMIN_PANEL_KEY environment variable to enable the admin panel.", status=503, mimetype="text/plain")
    return Response(PANEL_HTML, mimetype="text/html", headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})


def panel_user_row(u, now):
    return {"id": u["_id"], "name": u.get("name") or "", "username": u.get("username") or "",
            "points": int(u.get("points", 0) or 0), "done": int(u.get("done_tasks", u.get("tasks_done", 0)) or 0),
            "last_seen": u.get("last_seen"), "last_action": u.get("last_action") or "",
            "online": bool(u.get("last_seen") and now - float(u["last_seen"]) <= ONLINE_WINDOW_SEC)}


@app.post("/api/panel/stats")
def panel_stats():
    if not panel_authorized():
        return jsonify(error="auth"), 401
    now = time.time()
    cnt = lambda q: db.users.count_documents(q)
    points = list(db.users.aggregate([{"$group": {"_id": None, "s": {"$sum": "$points"}}}]))
    cards = {"online_now": cnt({"last_seen": {"$gte": now - ONLINE_WINDOW_SEC}}), "online_1h": cnt({"last_seen": {"$gte": now - 3600}}),
             "active_24h": cnt({"last_seen": {"$gte": now - 86400}}), "users": cnt({}),
             "new_24h": cnt({"joined": {"$gte": now - 86400}}), "new_7d": cnt({"joined": {"$gte": now - 7 * 86400}}),
             "banned": cnt({"banned": True}), "active_campaigns": db.campaigns.count_documents({"status": "active"}),
             "pending": db.completions.count_documents({"status": "pending"}),
             "count_pending": db.completions.count_documents({"status": "count_pending"}),
             "paid": db.completions.count_documents({"status": "paid"}), "points": int(points[0]["s"]) if points else 0}
    online = [panel_user_row(u, now) for u in db.users.find({"last_seen": {"$gte": now - ONLINE_WINDOW_SEC}}).sort("last_seen", -1).limit(60)]
    posts = [{"post": w["_id"], "total": w.get("total"), "updated_at": w.get("updated_at"), "bot_emoji": w.get("bot_emoji"),
              "nudge_ok": w.get("nudge_ok"), "nudge_err": w.get("nudge_err")}
             for w in db.reaction_watch.find({}).sort("updated_at", -1).limit(20)]
    return jsonify(ok=True, cards=cards, online=online, posts=posts)


@app.post("/api/panel/userbot")
def panel_userbot():
    from bot_userbot_reader import UB    # late binding: defined in a later part
    if not panel_authorized():
        return jsonify(error="auth"), 401
    body = request.get_json(silent=True) or {}
    return jsonify(UB.op(str(body.get("op") or "status"), body))


@app.post("/api/panel/users")
def panel_users():
    if not panel_authorized():
        return jsonify(error="auth"), 401
    body = request.get_json(silent=True) or {}
    q, skip = str(body.get("q") or "").strip()[:40], max(0, min(int(body.get("skip") or 0), 100000))
    query = {}
    if q:
        if q.lstrip("@").isdigit():
            query = {"_id": int(q.lstrip("@"))}
        else:
            rx = re.compile(re.escape(q.lstrip("@")), re.I)
            query = {"$or": [{"name": rx}, {"username": rx}]}
    now = time.time()
    docs = db.users.find(query).sort([("last_seen", -1), ("joined", -1)]).skip(skip).limit(30)
    return jsonify(ok=True, users=[panel_user_row(u, now) for u in docs])