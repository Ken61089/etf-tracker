# -*- coding: utf-8 -*-
"""產生自包含的網頁儀表板（資料直接內嵌，點兩下即可開啟，免伺服器）。"""

import json


def _fmt(n):
    return f"{n:,}"


def _delta(n):
    sign = "+" if n > 0 else ""
    return f"{sign}{n:,}"


def render(payload):
    data_json = json.dumps(payload, ensure_ascii=False)
    return PAGE.replace("/*__DATA__*/", data_json)


PAGE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>主動型 ETF 每日持股追蹤</title>
<style>
  :root{
    --bg:#0f1115; --card:#181b22; --line:#262b36; --txt:#e6e9ef; --sub:#9aa4b2;
    --buy:#ef4444; --buy-bg:#3a1d1f; --sell:#22c55e; --sell-bg:#16301f;
    --accent:#5b8cff;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--txt);
    font-family:-apple-system,"PingFang TC","Microsoft JhengHei",Helvetica,Arial,sans-serif;
    line-height:1.5;padding:24px 16px 64px}
  .wrap{max-width:1100px;margin:0 auto}
  header{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;margin-bottom:8px}
  h1{font-size:22px;margin:0}
  .meta{color:var(--sub);font-size:13px}
  .tabs{display:flex;gap:8px;flex-wrap:wrap;margin:20px 0}
  .tab{padding:8px 14px;border:1px solid var(--line);border-radius:999px;
    background:var(--card);color:var(--sub);cursor:pointer;font-size:14px}
  .tab.active{color:#fff;border-color:var(--accent);background:#1d2740}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;
    padding:18px 18px 6px;margin-bottom:22px}
  .card h2{font-size:18px;margin:0 0 2px}
  .card .sub{color:var(--sub);font-size:13px;margin-bottom:14px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  .box{min-width:0;overflow-x:auto}
  .dsel{flex-wrap:wrap}
  .dsel select{min-width:0;max-width:100%}
  @media(max-width:720px){.grid{grid-template-columns:minmax(0,1fr)}}
  .box{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#13161c}
  .box h3{font-size:14px;margin:0 0 10px;display:flex;align-items:center;gap:6px}
  .pill{font-size:11px;color:var(--sub);font-weight:400}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
  th{color:var(--sub);font-weight:500;font-size:12px}
  td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
  .buy{color:var(--buy)} .sell{color:var(--sell)}
  .tag{display:inline-block;font-size:10px;padding:1px 6px;border-radius:5px;margin-left:6px}
  .tag.new{background:var(--buy-bg);color:var(--buy)}
  .tag.rm{background:var(--sell-bg);color:var(--sell)}
  .chip{display:inline-block;font-size:11px;padding:2px 7px;border-radius:6px;
    margin:2px 3px 2px 0;border:1px solid var(--line);white-space:nowrap}
  .chip.buy{background:var(--buy-bg);color:#ffb4b4;border-color:#5a2a2c}
  .chip.sell{background:var(--sell-bg);color:#a7e8bf;border-color:#1f5236}
  .chip.trust{background:#2a2410;color:#e8d27a;border-color:#5a4d18}
  .chip.foreign{background:#10242c;color:#8fd8ec;border-color:#1d5260}
  .tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
  .rk2{display:block;font-size:11px;color:var(--sub);font-weight:400}
  .dates{color:var(--sub);font-size:13px;margin:2px 0 0}
  .dates b{color:var(--txt);font-weight:600;font-variant-numeric:tabular-nums}
  .dates .lag{color:#e8d27a}
  table.mine th{white-space:normal;vertical-align:bottom}
  table.mine td{border-bottom:0}
  table.mine tbody tr.m td{border-top:1px solid var(--line)}
  table.mine tr.e td{padding-top:0;white-space:normal}
  table.mine td:first-child{white-space:normal;min-width:4em}
  table.mine .gh th{border-bottom:0;padding-bottom:0;font-size:11px}
  table.mine .l{border-left:1px solid var(--line)}
  table.mine.lag td.i{opacity:.5}
  @media(max-width:560px){.box.mb{padding:10px 4px} .box.mb h3{padding:0 6px}
    table.mine th,table.mine td{padding:6px 4px} table.mine{font-size:12.5px} table.mine th{font-size:11px}}
  td.wrap{white-space:normal}
  .empty{color:var(--sub);font-size:13px;padding:8px 2px}
  .baseline{background:#2a2410;border:1px solid #5a4d18;color:#e8d27a;
    padding:10px 14px;border-radius:10px;font-size:13px;margin-bottom:14px}
  details{margin:6px 0 14px}
  summary{cursor:pointer;color:var(--accent);font-size:13px;padding:6px 0}
  .full td:first-child{white-space:normal}
  .page{display:none} .page.active{display:block}
  .unit-sw{display:inline-flex;margin-left:10px;border:1px solid var(--line);
    border-radius:8px;overflow:hidden;vertical-align:middle}
  .unit-sw button{background:transparent;color:var(--sub);border:0;cursor:pointer;
    font-size:12px;padding:4px 12px;font-family:inherit}
  .unit-sw button.on{background:var(--accent);color:#0b0d10;font-weight:600}
  /* 小宇式動作清單 */
  .fbar{display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 12px}
  .dsel{display:flex;align-items:center;gap:8px;margin:0 0 10px;font-size:13px;color:var(--sub)}
  .dsel select{background:#13161c;color:var(--txt);border:1px solid var(--line);border-radius:8px;
    padding:6px 10px;font-size:14px;font-family:inherit}
  .dsel button{background:#13161c;color:var(--txt);border:1px solid var(--line);border-radius:8px;
    padding:5px 10px;cursor:pointer;font-family:inherit}
  .dsel button:disabled{opacity:.35;cursor:default}
  .fchip{padding:6px 12px;border:1px solid var(--line);border-radius:10px;background:#13161c;
    color:var(--txt);cursor:pointer;font-size:14px;font-family:inherit}
  .fchip b{color:var(--sub);font-weight:400;margin-left:4px;font-variant-numeric:tabular-nums}
  .fchip.on{background:#0f766e;border-color:#14b8a6;color:#fff}
  .fchip.on b{color:#d5fff9}
  .alist{border:1px solid var(--line);border-radius:12px;overflow:hidden;margin-bottom:14px}
  .ahead,.arow{display:grid;grid-template-columns:28px minmax(0,1fr) 78px 64px 72px;
    gap:8px;align-items:start;padding:10px 12px}
  .ahead{color:var(--sub);font-size:12px;border-bottom:1px solid var(--line)}
  .ahead span{cursor:pointer;user-select:none;text-align:right}
  .ahead span.on{color:#2dd4bf;font-weight:600}
  .ahead span:nth-child(-n+2){text-align:left;cursor:default}
  .arow{border-top:1px solid var(--line);font-variant-numeric:tabular-nums}
  .arow:first-of-type{border-top:0}
  .arow .rk{color:var(--sub);font-size:13px;padding-top:2px}
  .arow .nm{border-left:3px solid transparent;padding-left:8px;min-width:0}
  .arow.add .nm,.arow.new .nm{border-left-color:var(--buy)}
  .arow.reduce .nm,.arow.clear .nm{border-left-color:var(--sell)}
  .arow .nm b{font-size:15px}
  .arow .cd{color:var(--sub);font-size:12px;margin:0 4px}
  .arow .nb{font-size:11px;font-weight:600;margin-right:3px}
  .arow .r{text-align:right;font-size:14px;padding-top:2px}
  .arow .ln2{grid-column:2/-1;font-size:12px;color:var(--sub);margin:-4px 0 0 11px;white-space:normal}
  .act{display:inline-block;font-size:11px;padding:1px 6px;border-radius:5px;margin-right:6px;font-weight:600}
  .act.add,.act.new{background:var(--buy-bg);color:var(--buy)}
  .act.reduce,.act.clear{background:var(--sell-bg);color:var(--sell)}
  @media(max-width:560px){.ahead,.arow{grid-template-columns:22px minmax(0,1fr) 60px 52px 56px;gap:6px;padding:9px 8px}
    .arow .r{font-size:13px}}
  /* 經理人在想什麼 */
  .ai-sum{background:linear-gradient(135deg,#1d2740,#181b22);border-color:#33467a}
  .ai-sum h2{font-size:19px}
  .ai-sum p,.ai-card p{font-size:15px;line-height:1.75;margin:8px 0 12px}
  .ai-card h3{font-size:16px;margin:0 0 2px;display:flex;flex-wrap:wrap;align-items:baseline;gap:8px}
  .hl{font-weight:600;color:#fff;font-size:15px;margin:6px 0 0}
  .ai-moves{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 12px}
  @media(max-width:560px){.ai-moves{grid-template-columns:1fr}}
  .ai-moves div{font-size:13px;color:var(--sub)}
  .ai-moves b{display:block;font-size:12px;margin-bottom:2px}
  .gobtn{background:transparent;border:0;color:var(--accent);cursor:pointer;font-size:13px;
    padding:0 0 12px;font-family:inherit}
  .note{color:var(--sub);font-size:12px;margin:0 0 14px}
  .esel{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px}
  .esel button{padding:6px 10px;border:1px solid var(--line);border-radius:10px;background:var(--card);
    color:var(--sub);cursor:pointer;font-size:13px;font-family:inherit;text-align:left}
  .esel button small{display:block;font-size:11px;opacity:.8}
  .esel button.on{color:#fff;border-color:var(--accent);background:#1d2740}
  footer{color:var(--sub);font-size:12px;text-align:center;margin-top:30px}
  a{color:var(--accent)}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>📊 主動型 ETF 每日持股追蹤</h1>
    <span class="meta" id="genAt"></span>
    <span class="unit-sw" id="unitSw">
      <button data-u="shares">股</button><button data-u="lots">張</button>
    </span>
  </header>
  <div class="dates" id="dates"></div>
  <div class="tabs" id="tabs"></div>
  <div id="pages"></div>
  <footer>
    資料來源：ETF 持股＝籌碼小宇（備援 MoneyDJ 理財網）、投信／外資買賣超＝證交所、櫃買中心 ｜ 紅=買入/新增，綠=賣出/剔除（依台股慣例）<br>
    比對基準為「資料日期」變化，非日曆日。<br>
    🙏 感謝 <a href="https://xiaoyu-etf.pages.dev/" target="_blank" rel="noopener">籌碼小宇 ETF</a> 公開整理主動型 ETF 持股與加減碼資料，更完整的分析請到原站查看。<br>
    「經理人在想什麼」由 AI（Claude）依持股異動推論，非經理人本人說法。<br>
    本網站僅供個人研究用途，非商業使用，不提供任何投資建議。
  </footer>
</div>

<script id="payload" type="application/json">/*__DATA__*/</script>
<script>
const DATA = JSON.parse(document.getElementById('payload').textContent);
// 單位切換:股(原始資料) / 張(=股/1000,零股會有小數)。選擇記在 localStorage。
let UNIT = (localStorage.getItem('etfUnit') === 'lots') ? 'lots' : 'shares';
const unitName = () => (UNIT === 'lots' ? '張' : '股');
function numStr(n){
  if(n==null) return '';
  const v = Number(n);
  if(UNIT === 'lots') return (v/1000).toLocaleString(undefined,{maximumFractionDigits:2});
  return v.toLocaleString();
}
const fmt = n => (n==null?'':numStr(n));
const delta = n => (n>0?'+':'') + numStr(n);

document.getElementById('genAt').textContent = '更新時間：' + DATA.generated_at;

// ===== 資料日期:投信/外資與主動 ETF 不是同一天,就不做任何交叉比對 =====
const D = DATA.dates;
const md = d => d ? d.slice(5).replace('-','/') : '—';
const etfReady = `${md(D.etf)}・${D.etf_ready}/${D.etf_total} 檔已更新`;
function lagText(){
  if(D.synced) return '';
  if(!D.inst) return '外資投信沒有資料';
  return D.inst < D.etf ? `外資投信停在 ${md(D.inst)}，主動 ETF 是 ${md(D.etf)}`
                        : `主動 ETF 停在 ${md(D.etf)}，外資投信是 ${md(D.inst)}`;
}
const lagNote = () => D.synced ? '' :
  `<div class="baseline">⏳ ${lagText()}。日期不同，交叉比對停用，等兩邊同一天才恢復。</div>`;
const lateNote = () => (D.etf_late||[]).length
  ? `<div class="note">還沒更新到 ${md(D.etf)}、不列入計算：${D.etf_late.map(e=>`${shortName(e.name)}（${md(e.date)}）`).join('、')}</div>` : '';
document.getElementById('dates').innerHTML =
  `資料日期｜主動 ETF <b>${md(D.etf)}</b>（${D.etf_ready}/${D.etf_total} 檔）・外資投信 <b class="${D.synced?'':'lag'}">${md(D.inst)}</b>`+
  (D.synced ? '' : ` <span class="lag">⏳ ${lagText()}，交叉比對停用</span>`);

// ===== 各 ETF:小宇式「全部/新增/加碼/減碼/出清」清單 =====
const ACTS = [['all','全部'],['new','新增'],['add','加碼'],['reduce','減碼'],['clear','出清']];
const ACT_LABEL = {new:'新增', add:'加碼', reduce:'減碼', clear:'出清'};
const VIEW = {};   // etfid -> {f:篩選, k:排序欄, d:方向, i:第幾個資料日(0=最新)}
const getView = e => VIEW[e.etfid] || (VIEW[e.etfid] = {f:'all', k:'mv', d:-1, i:0});
const curDay = e => e.history[getView(e).i] || {rows:[]};
const sgn = (v,dig=2) => (v>0?'+':'') + v.toFixed(dig);

function actList(e){
  const v = getView(e);
  let rows = curDay(e).rows.filter(r => v.f==='all' || r.act===v.f);
  const key = r => (v.k==='mv' ? (r.mv ?? -1) : v.k==='pct' ? r.pct : r.shares);
  rows = rows.slice().sort((a,b)=> (key(a)-key(b))*v.d || Math.abs(b.delta)-Math.abs(a.delta));
  const arrow = k => v.k===k ? (v.d<0?' ▾':' ▴') : ' ⇅';
  const head = `<div class="ahead"><span>#</span><span>標的</span>
    <span class="${v.k==='mv'?'on':''}" data-sort="mv">市值億${arrow('mv')}</span>
    <span class="${v.k==='pct'?'on':''}" data-sort="pct">權重${arrow('pct')}</span>
    <span class="${v.k==='shares'?'on':''}" data-sort="shares">${unitName()}數${arrow('shares')}</span></div>`;
  if(!rows.length) return `<div class="alist">${head}<div class="empty" style="padding:12px">— 無 —</div></div>`;
  return `<div class="alist">${head}` + rows.map((r,i)=>{
    const buy = r.delta>0;
    const nb = (r.nbuy?`<span class="nb buy">買${r.nbuy}</span>`:'') + (r.nsell?`<span class="nb sell">賣${r.nsell}</span>`:'');
    const ln2 = r.act==='hold' ? '' : `<div class="ln2"><span class="act ${r.act}">${ACT_LABEL[r.act]}</span>`+
      `<span class="${buy?'buy':'sell'}">${delta(r.delta)} ${unitName()}</span>`+
      (r.dmoney!=null?` · <span class="${buy?'buy':'sell'}">${sgn(r.dmoney)} 億</span>`:'')+
      (r.dpct!=null?` · 權重 <span class="${r.dpct>0?'buy':r.dpct<0?'sell':''}">${sgn(r.dpct)}%</span>`:'')+`</div>`;
    return `<div class="arow ${r.act}"><span class="rk">${i+1}</span>
      <div class="nm"><b>${r.name}</b><span class="cd">${r.ticker}</span>${nb}</div>
      <span class="r">${r.mv!=null?r.mv.toFixed(2):'—'}</span>
      <span class="r">${r.pct.toFixed(2)}%</span>
      <span class="r">${fmt(r.shares)}</span>${ln2}</div>`;
  }).join('') + `</div>`;
}

function renderEtf(e){
  const baseline = e.is_baseline
    ? `<div class="baseline">⚠️ 這是第一次建立基準（目前只有一份資料日期 ${e.data_date}）。等下一次資料日期更新後，就會自動顯示新增 / 加碼 / 減碼 / 出清。</div>`
    : '';
  // 落後判斷以「其他 ETF 已有的最新資料日」為準（用今天比會在週末、假日誤報）
  const stale = (e.data_date < latestEtfDate())
    ? `<div class="baseline">⏳ 此檔來源（${e.source==='xiaoyu'?'籌碼小宇':'MoneyDJ'}）資料日期為 ${e.data_date}，其他 ETF 已更新到 ${latestEtfDate()}。系統每小時會再試，更新後此處會自動刷新。</div>`
    : '';
  const v = getView(e);
  const day = curDay(e);
  const cnt = k => k==='all' ? day.rows.length : day.rows.filter(r=>r.act===k).length;
  const dsel = e.history.length ? `<div class="dsel">資料日
    <button data-step="1" ${v.i>=e.history.length-1?'disabled':''}>‹ 前一日</button>
    <select data-date>${e.history.map((h,i)=>`<option value="${i}" ${i===v.i?'selected':''}>${h.date}（對比 ${h.prev_date}）</option>`).join('')}</select>
    <button data-step="-1" ${v.i<=0?'disabled':''}>後一日 ›</button></div>` : '';
  return `<div class="card" data-etf="${e.etfid}">
    <h2>${e.fund_name} <span class="pill">${e.etfid}</span></h2>
    <div class="sub">資料日期 ${day.date||e.data_date}　持股 ${day.holdings_count||e.holdings_count} 檔　${day.prev_date?`（對比 ${day.prev_date} → ${day.date}）`:""}${v.i===0?`　來源 ${e.source==="xiaoyu"?"籌碼小宇":"MoneyDJ（備援）"}`:""}</div>
    ${stale}${baseline}
    ${dsel}
    <div class="fbar">${ACTS.map(([k,l])=>`<button class="fchip ${v.f===k?'on':''}" data-f="${k}">${l}<b>${cnt(k)}</b></button>`).join('')}</div>
    <div class="alist-wrap">${actList(e)}</div>
    <div class="sub">市值＝持有股數 × 當日收盤價；金額＝買賣張數 × 當日成交均價（最新一日直接用小宇的數字）；買N／賣N＝追蹤的 ${DATA.etfs.length} 檔中當天有幾檔加碼／減碼。完整持股每日存檔於 <a href="archive/${e.etfid}.csv">archive/${e.etfid}.csv</a>。</div>
  </div>`;
}

// 篩選 / 排序點擊(事件委派,只重繪該檔清單)
document.addEventListener('click', ev=>{
  const card = ev.target.closest('.card[data-etf]');
  if(!card) return;
  const e = DATA.etfs.find(x=>x.etfid===card.dataset.etf);
  const v = VIEW[e.etfid];
  const f = ev.target.closest('[data-f]'), so = ev.target.closest('[data-sort]');
  if(f){ v.f = f.dataset.f;
    card.querySelectorAll('.fchip').forEach(b=>b.classList.toggle('on', b===f)); }
  else if(so){ const k = so.dataset.sort; v.d = (v.k===k) ? -v.d : -1; v.k = k; }
  else if(ev.target.closest('[data-step]')){
    v.i = Math.min(e.history.length-1, Math.max(0, v.i + Number(ev.target.closest('[data-step]').dataset.step)));
    card.outerHTML = renderEtf(e); return;
  }
  else return;
  card.querySelector('.alist-wrap').innerHTML = actList(e);
});
document.addEventListener('change', ev=>{
  if(!ev.target.matches('select[data-date]')) return;
  const card = ev.target.closest('.card[data-etf]');
  const e = DATA.etfs.find(x=>x.etfid===card.dataset.etf);
  getView(e).i = Number(ev.target.value);
  card.outerHTML = renderEtf(e);
});

// ===== 經理人在想什麼(AI 推論) =====
const esc = s => String(s ?? '').replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const AN = DATA.analysis || [];
let AI_I = 0;
const aumStr = v => v ? `規模約 ${Math.round(v).toLocaleString()} 億` : '';

function topMoves(e, date){
  const day = (e && e.history.find(h=>h.date===date)) || null;
  if(!day) return '';
  const size = r => r.dmoney!=null ? Math.abs(r.dmoney) : Math.abs(r.delta)/1e6;
  const pick = acts => day.rows.filter(r=>acts.includes(r.act)).sort((a,b)=>size(b)-size(a)).slice(0,4);
  const line = r => `${ACT_LABEL[r.act]} ${esc(r.name)} ${delta(r.delta)} ${unitName()}`+
    (r.dmoney!=null?`（${sgn(r.dmoney)} 億）`:'');
  const b = pick(['new','add']), s = pick(['reduce','clear']);
  return `<div class="ai-moves">
    <div><b class="buy">🔴 主要買進</b>${b.map(line).join('<br>')||'—'}</div>
    <div><b class="sell">🟢 主要賣出</b>${s.map(line).join('<br>')||'—'}</div></div>`;
}

function renderAnalysis(){
  if(!AN.length){
    return `<div class="card"><h2>🧠 經理人在想什麼</h2>
      <div class="baseline">尚未產生分析。每天持股更新後會自動請 AI 分析市值前五大主動 ETF 的加減碼（需要在 GitHub 設定 ANTHROPIC_API_KEY）。</div></div>`;
  }
  const a = AN[AI_I];
  const dsel = `<div class="dsel">分析日
    <button data-ai-step="1" ${AI_I>=AN.length-1?'disabled':''}>‹ 前一日</button>
    <select data-ai-date>${AN.map((x,i)=>`<option value="${i}" ${i===AI_I?'selected':''}>${x.date}</option>`).join('')}</select>
    <button data-ai-step="-1" ${AI_I<=0?'disabled':''}>後一日 ›</button></div>`;
  const pend = (a.pending||[]).length
    ? `<div class="note">⏳ 前五大中未納入本日分析（資料尚未更新到 ${a.date} 或當日無異動）：${a.pending.map(id=>{
        const e = DATA.etfs.find(x=>x.etfid===id); return esc(e?e.fund_name:id);}).join('、')}</div>` : '';
  const cards = a.etfs.map(x=>{
    const e = DATA.etfs.find(y=>y.etfid===x.etfid);
    const chips = (x.up||[]).map(t=>`<span class="chip buy">▲ ${esc(t)}</span>`).join('') +
                  (x.down||[]).map(t=>`<span class="chip sell">▼ ${esc(t)}</span>`).join('');
    return `<div class="card ai-card">
      <h3>${esc(x.fund_name)} <span class="pill">${x.etfid}　${aumStr(x.aum)}</span></h3>
      <div class="hl">${esc(x.headline)}</div>
      <p>${esc(x.analysis)}</p>
      ${chips?`<div style="margin:0 0 12px">${chips}</div>`:''}
      ${topMoves(e, a.date)}
      <button class="gobtn" data-goto="${x.etfid}">看 ${x.etfid} 完整明細 ›</button>
    </div>`;
  }).join('');
  return `<div id="aiWrap">${dsel}
    <div class="card ai-sum">
      <h2>📝 本日小結 <span class="pill">${a.date}・市值前五大主動 ETF</span></h2>
      <div class="hl" style="margin-top:8px">${esc(a.summary.headline)}</div>
      <p>${esc(a.summary.text)}</p>
    </div>
    ${pend}${cards}
    <div class="note">以上由 AI（${esc(a.model)}）依當日持股異動推論經理人可能的想法，產業判斷為推論、非經理人說法；張數與金額以本站資料為準。前五大＝統一台股增長、統一升級50 固定納入，其餘依估算規模（持股市值 ÷ 權重）排序。分析時間 ${esc(a.generated_at)}。</div>
  </div>`;
}

document.addEventListener('click', ev=>{
  const st = ev.target.closest('[data-ai-step]');
  if(st){
    AI_I = Math.min(AN.length-1, Math.max(0, AI_I + Number(st.dataset.aiStep)));
    document.getElementById('aiWrap').outerHTML = renderAnalysis();
    return;
  }
  const go = ev.target.closest('[data-goto]');
  if(go){ SEL = go.dataset.goto; DETAIL_TAB.click(); paintDetail(); window.scrollTo(0,0); return; }
  const pk = ev.target.closest('[data-pick]');
  if(pk){ SEL = pk.dataset.pick; paintDetail(); }
});
document.addEventListener('change', ev=>{
  if(!ev.target.matches('select[data-ai-date]')) return;
  AI_I = Number(ev.target.value);
  document.getElementById('aiWrap').outerHTML = renderAnalysis();
});

// ===== 各檔明細:上方選 ETF(依規模排序,⭐=前五大) =====
let SEL = (DATA.top && DATA.top[0]) || (DATA.etfs[0] && DATA.etfs[0].etfid);
let DETAIL_TAB = null;
function paintDetail(){
  const top = DATA.top || [];
  document.getElementById('esel').innerHTML = DATA.etfs.map(e=>`<button data-pick="${e.etfid}" class="${e.etfid===SEL?'on':''}">
    ${top.includes(e.etfid)?'⭐ ':''}${esc(shortName(e.fund_name))}<small>${e.etfid}${e.aum?'・'+Math.round(e.aum).toLocaleString()+' 億':''}${e.data_date<latestEtfDate()?'・⏳':''}</small></button>`).join('');
  const e = DATA.etfs.find(x=>x.etfid===SEL) || DATA.etfs[0];
  document.getElementById('etfDetail').innerHTML = e ? renderEtf(e) : '';
}

// ===== 跨 ETF 共同動作 =====
const shortName = n => n.replace(/^主動/,'');
// 投信/外資買賣超查表(同一天才標)
const INST = [['trust','投信','🏦'],['foreign','外資','🌏']];
const INST_MAP = {};
INST.forEach(([kind])=>{
  INST_MAP[kind] = {};
  if(!D.synced || !DATA[kind]) return;
  ['twse','tpex'].forEach(k=>['buy','sell'].forEach(side=>
    DATA[kind][k][side].forEach(r=>{ INST_MAP[kind][r.ticker] = r; })));
});
function instChips(ticker){
  return INST.map(([kind,who,icon])=>{
    const r = INST_MAP[kind][ticker];
    return r ? `<span class="chip ${kind}">${icon} ${who}${r.lots>0?'買超':'賣超'} ${r.lots.toLocaleString()} 張</span>` : '';
  }).join('');
}
const latestEtfDate = () => D.etf || '';

function consTable(list, kind){
  const th = DATA.consensus.threshold;
  if(!list.length) return `<div class="empty">— ${md(D.etf)} 沒有 ${th} 家以上同步${kind==='buy'?'買進/新增':'賣出/剔除'} —</div>`;
  const cls = kind==='buy'?'buy':'sell';
  return `<table><thead><tr>
      <th>個股</th><th class="num">家數</th><th>哪幾檔 ETF（變化${unitName()}數）</th>
    </tr></thead><tbody>` +
    list.map(x=>`<tr>
      <td class="wrap">${x.name}<span class="pill"> ${x.ticker}</span><br>${instChips(x.ticker)}</td>
      <td class="num ${cls}" style="font-weight:600">${x.count} 家${x.flag_count?`<br><span class="pill">${kind==='buy'?'🆕 新進':'✖ 剔除'} ${x.flag_count}</span>`:''}</td>
      <td class="wrap">${x.etfs.map(e=>`<span class="chip ${cls}">${shortName(e.fund_name)} ${delta(e.delta)}${e.is_new?' 🆕':''}${e.is_removed?' ✖':''}</span>`).join('')}</td>
    </tr>`).join('') + `</tbody></table>`;
}

function divTable(list){
  if(!list.length) return `<div class="empty">— ${md(D.etf)} 沒有同一檔同時被買進與賣出 —</div>`;
  return `<table><thead><tr>
      <th>個股</th><th>🔴 買進方</th><th>🟢 賣出方</th>
    </tr></thead><tbody>` +
    list.map(x=>`<tr>
      <td>${x.name}<span class="pill"> ${x.ticker}</span><br><span class="pill">${x.buy_count}買 / ${x.sell_count}賣</span></td>
      <td class="wrap">${x.buyers.map(e=>`<span class="chip buy">${shortName(e.fund_name)} ${delta(e.delta)}${e.is_new?' 🆕':''}</span>`).join('')}</td>
      <td class="wrap">${x.sellers.map(e=>`<span class="chip sell">${shortName(e.fund_name)} ${delta(e.delta)}${e.is_removed?' ✖':''}</span>`).join('')}</td>
    </tr>`).join('') + `</tbody></table>`;
}

function renderConsensus(c){
  if(!c.has_data){
    return `<div class="card"><h2>🤝 跨 ETF 共同動作</h2>
      <div class="baseline">⚠️ 目前各檔多為首次建立基準，還沒有可比對的變化。等資料日期更新、且有至少一檔產生變化後，這裡會列出「多檔 ETF 在同一天對同一檔股票做出相同動作」的個股。</div></div>`;
  }
  const none = (!c.buy.length && !c.sell.length)
    ? `<div class="baseline">${md(D.etf)} 沒有 ${c.threshold} 家以上 ETF 對同一檔股票做出相同方向的動作。</div>` : '';
  return `<div class="card">
    <h2>🤝 跨 ETF 共同動作 <span class="pill">${etfReady}・${c.threshold} 家以上同動作</span></h2>
    <div class="sub">同一天有多檔 ETF 對同一檔股票做出相同方向（買進 / 賣出）的動作，視為投信共識訊號。家數越多訊號越強。</div>
    ${lateNote()}${D.synced?'':`<div class="baseline">⏳ ${lagText()}。日期不同，個股旁不標外資投信張數。</div>`}
    ${none}
    <div class="grid">
      <div class="box"><h3>🔴 多檔同步買進 / 新增 <span class="pill">${c.buy.length}</span></h3>${consTable(c.buy,'buy')}</div>
      <div class="box"><h3>🟢 多檔同步賣出 / 剔除 <span class="pill">${c.sell.length}</span></h3>${consTable(c.sell,'sell')}</div>
    </div>
    <div class="box" style="margin-top:14px"><h3>⚖️ 分歧：同一檔有人買、有人賣 <span class="pill">${(c.diverge||[]).length}</span></h3>${divTable(c.diverge||[])}</div>
  </div>`;
}

// ===== 投信買賣超 =====
function etfChips(list){
  if(!list || !list.length) return '<span class="pill">—</span>';
  return list.map(e=>`<span class="chip ${e.delta>0?'buy':'sell'}">${shortName(e.fund_name)} ${delta(e.delta)}${e.is_new?' 🆕':''}${e.is_removed?' ✖':''}</span>`).join('');
}
function trustTable(list, kind){
  if(!list || !list.length) return '<div class="empty">— 無 —</div>';
  const cls = kind==='buy'?'buy':'sell';
  return `<table><thead><tr>
      <th class="num">#</th><th>個股</th><th class="num">超張數</th><th class="num">收盤</th><th class="num">漲跌</th>${D.synced?'<th>主動 ETF 同日動作</th>':''}
    </tr></thead><tbody>` +
    list.map(r=>`<tr>
      <td class="num">${r.rank}</td>
      <td>${r.name}<span class="pill"> ${r.ticker}</span></td>
      <td class="num ${cls}">${r.lots.toLocaleString()}</td>
      <td class="num">${r.close ?? '—'}</td>
      <td class="num">${esc(r.chg)||'—'}</td>
      ${D.synced?`<td class="wrap">${etfChips(r.etfs)}</td>`:''}
    </tr>`).join('') + `</tbody></table>`;
}
function crossTable(list, kind, who){
  if(!list.length) return `<div class="empty">— ${md(D.inst)} 沒有${who}${kind==='buy'?'買超':'賣超'}且主動 ETF 同步${kind==='buy'?'加碼':'減碼'}的個股 —</div>`;
  const cls = kind==='buy'?'buy':'sell';
  return `<table><thead><tr>
      <th>個股</th><th class="num">${who}超張數</th><th>同向的主動 ETF（變化${unitName()}數）</th>
    </tr></thead><tbody>` +
    list.map(r=>`<tr>
      <td>${r.name}<span class="pill"> ${r.ticker}・${r.market}</span></td>
      <td class="num ${cls}" style="font-weight:600">${r.lots.toLocaleString()}<br><span class="pill">${r.etfs.length} 檔 ETF 同向</span></td>
      <td class="wrap">${etfChips(r.etfs)}</td>
    </tr>`).join('') + `</tbody></table>`;
}
// 投信、外資共用同一版面
function renderInst(t, who, icon){
  const note = who==='外資' ? '外資排行常有債券 ETF、主動 ETF（申購）上榜，照原始排行列出。' : '';
  const cross = !D.synced ? `<div class="card">
    <h2>${icon} ${who} × 主動 ETF 同向</h2>${lagNote()}</div>` : `<div class="card">
    <h2>${icon} ${who} × 主動 ETF 同向 <span class="pill">兩邊都是 ${md(t.data_date)}</span></h2>
    <div class="sub">${who}買賣超排行（上市＋上櫃前 50）中，追蹤的主動 ETF 同一天也同方向加碼／減碼的個股。ETF 家數越多排越前面。</div>
    ${lateNote()}
    <div class="grid">
      <div class="box"><h3>🔴 ${who}買超 ＋ ETF 加碼 <span class="pill">${t.cross.buy.length}</span></h3>${crossTable(t.cross.buy,'buy',who)}</div>
      <div class="box"><h3>🟢 ${who}賣超 ＋ ETF 減碼 <span class="pill">${t.cross.sell.length}</span></h3>${crossTable(t.cross.sell,'sell',who)}</div>
    </div>
  </div>`;
  return cross + [['twse','上市'],['tpex','上櫃']].map(([k,label])=>`<div class="card">
    <h2>${label}${who}買賣超一日排行 <span class="pill">${md(t.data_date)}・單位：張</span></h2>
    <div class="sub">來源：${k==='twse'?'證交所':'櫃買中心'}三大法人買賣超，各取前 50。當晚是初版，到隔天早上都可能修正。${D.synced?'最右欄標出追蹤的主動 ETF 同一天對該股的加減碼。':''}${note}</div>
    <div class="box" style="margin-bottom:14px"><h3>🔴 買超 <span class="pill">${t[k].buy.length}</span></h3><div class="tscroll">${trustTable(t[k].buy,'buy')}</div></div>
    <div class="box" style="margin-bottom:14px"><h3>🟢 賣超 <span class="pill">${t[k].sell.length}</span></h3><div class="tscroll">${trustTable(t[k].sell,'sell')}</div></div>
  </div>`).join('');
}

// ===== 外資投信共同買超 =====
const CO_SHOW = 30;   // 共同買超先列前 30 檔，其餘收進「顯示其餘」
function coRows(list, kind, from){
  const cls = kind==='buy'?'buy':'sell';
  return list.map((r,i)=>`<tr>
      <td class="num">${from+i+1}</td>
      <td>${esc(r.name)}<span class="pill"> ${r.ticker}・${r.market}</span><span class="rk2">收盤 ${r.close ?? '—'}・漲跌 ${esc(r.chg)||'—'}</span></td>
      <td class="num ${cls}">${r.f_lots.toLocaleString()}</td>
      <td class="num ${cls}">${r.t_lots.toLocaleString()}</td>
      <td class="num ${cls}" style="font-weight:600">${r.amount!=null?r.amount.toFixed(2)+' 億':'—'}${r.pct_vol!=null?`<span class="rk2">占成交量 ${Math.abs(r.pct_vol)}%</span>`:''}</td>
      ${D.synced?`<td class="wrap">${etfChips(r.etfs)}</td>`:''}
    </tr>`).join('');
}
function coTable(list, kind){
  const word = kind==='buy' ? '買超' : '賣超';
  if(!list.length) return `<div class="empty">— ${md(D.inst)} 沒有外資、投信同時${word}的個股 —</div>`;
  const head = `<thead><tr>
      <th class="num">#</th><th>個股</th><th class="num">🌏 外資(張)</th><th class="num">🏦 投信(張)</th>
      <th class="num">合計約</th>${D.synced?'<th>主動 ETF 同向</th>':''}</tr></thead>`;
  const rest = list.slice(CO_SHOW);
  return `<div class="tscroll"><table>${head}<tbody>${coRows(list.slice(0,CO_SHOW), kind, 0)}</tbody></table></div>` +
    (rest.length ? `<details><summary>顯示其餘 ${rest.length} 檔</summary>
      <div class="tscroll"><table>${head}<tbody>${coRows(rest, kind, CO_SHOW)}</tbody></table></div></details>` : '');
}
function renderCo(c){
  return `<div class="card">
    <h2>👥 外資投信共同買超 <span class="pill">${md(c.data_date)}</span></h2>
    <div class="sub">同一天外資（不含外資自營商）與投信都買超的個股，依合計金額排序。資料：證交所、櫃買中心三大法人買賣超（全市場），當晚是初版，到隔天早上都可能修正。
      合計約＝（外資＋投信股數）× 收盤價，是估算；占成交量＝兩者合計 ÷ 當日成交股數。只列 4 位數普通股（排除 ETF、債券 ETF、特別股）。</div>
    ${D.synced?'':`<div class="baseline">⏳ ${lagText()}。日期不同，不標主動 ETF 同向。</div>`}
    <div class="box" style="margin-bottom:14px"><h3>🔴 共同買超 <span class="pill">${c.buy.length} 檔</span></h3>${coTable(c.buy,'buy')}</div>
  </div>
  <div class="card">
    <h2>👥 外資投信共同賣超 <span class="pill">${md(c.data_date)}</span></h2>
    <div class="sub">同上，外資與投信同一天都賣超的個股。</div>
    <div class="box" style="margin-bottom:14px"><h3>🟢 共同賣超 <span class="pill">${c.sell.length} 檔</span></h3>${coTable(c.sell,'sell')}</div>
  </div>`;
}

// ===== 我的產業 =====
let MINE = 'all';
const lotCell = n => `<span class="${n>0?'buy':n<0?'sell':''}">${n>0?'+':''}${n.toLocaleString()}</span>`;
function dayCell(s){
  const one = (who,n,more) => n ? `${who}${more?'≥':''}${n}` : '';
  return [one('外',s.f,s.f_more), one('投',s.t,s.t_more)].filter(Boolean).join('<br>') || '—';
}
function etfCell(r){
  const b = r.etf_buy.length, s = r.etf_sell.length;
  return [b?`<b class="buy">買${b}</b>`:'', s?`<b class="sell">賣${s}</b>`:''].filter(Boolean).join(' ') || '—';
}
function mineTable(rows){
  return `<div class="tscroll"><table class="mine${D.synced?'':' lag'}"><thead>
    <tr class="gh"><th></th><th colspan="4" class="l">外資投信 ${md(D.inst)}</th><th class="num l">ETF ${md(D.etf)}</th></tr>
    <tr><th>個股</th><th class="num l">外資</th><th class="num">投信</th><th class="num">連買天數</th><th class="num">占成交量</th><th class="num l">主動ETF 家數</th></tr>
    </thead><tbody>` + rows.map(r=>{
      const i = r.inst;
      const cells = i ? `<td class="num i l">${lotCell(i.f)}</td><td class="num i">${lotCell(i.t)}</td>
        <td class="num i">${dayCell(i.days)}</td><td class="num i">${i.pct_vol!=null?sgn(i.pct_vol,1)+'%':'—'}</td>`
        : `<td class="i l" colspan="4"><span class="pill">${D.inst?'沒有三大法人資料（興櫃）':'沒有資料'}</span></td>`;
      const who = [...r.etf_buy, ...r.etf_sell];
      return `<tr class="m" data-tk="${r.ticker}"><td>${esc(r.name)}<span class="rk2">${r.ticker}</span></td>${cells}<td class="num l">${etfCell(r)}</td></tr>`+
        (who.length?`<tr class="e"><td colspan="6">${etfChips(who)}</td></tr>`:'');
    }).join('') + `</tbody></table></div>`;
}
function renderMine(){
  const gs = DATA.mine, on = gs.filter(g=>MINE==='all'||g.name===MINE);
  return `<div class="card" id="mineCard">
    <h2>🎯 我的產業 <span class="pill">外資投信 ${md(D.inst)}・主動 ETF ${etfReady}</span></h2>
    <div class="sub">外資、投信單位是張。連買天數＝各自連續買超幾天，「外3」是外資連買 3 天，有賣超或不到 1 張就歸零，≥ 表示存檔只到這裡、實際可能更久。占成交量＝（外資＋投信）÷ 當日成交股數，負數是賣超。
      家數＝${D.etf_total} 檔主動 ETF 當天有幾家買進／賣出。ETF 買進家數多的排前面。</div>
    ${D.synced?'':`<div class="baseline">⏳ ${lagText()}。左右兩邊不是同一天，不要互相對照（外資投信已調淡）。</div>`}
    ${lateNote()}
    <div class="fbar">${[['all','全部',gs.reduce((n,g)=>n+g.rows.length,0)],...gs.map(g=>[g.name,g.name,g.rows.length])]
      .map(([k,l,n])=>`<button class="fchip ${MINE===k?'on':''}" data-mine="${esc(k)}">${esc(l)}<b>${n}</b></button>`).join('')}</div>
    ${on.map(g=>`<div class="box mb" style="margin-bottom:14px"><h3>${esc(g.name)} <span class="pill">${g.rows.length} 檔</span></h3>${mineTable(g.rows)}</div>`).join('')}
  </div>`;
}
document.addEventListener('click', ev=>{
  const b = ev.target.closest('[data-mine]');
  if(!b) return;
  MINE = b.dataset.mine;
  document.getElementById('mineCard').outerHTML = renderMine();
});

// ===== 分頁建立 =====
const tabs = document.getElementById('tabs');
const pages = document.getElementById('pages');

let ACTIVE = 0;  // 目前分頁,切換單位重繪後要留在原地

function addTab(label, contentHtml, active){
  const idx = document.querySelectorAll('.tab').length;
  const t=document.createElement('div');
  t.className='tab'+(active?' active':''); t.innerHTML=label;
  const p=document.createElement('div');
  p.className='page'+(active?' active':''); p.id='pg'+idx;
  p.innerHTML=contentHtml;
  t.onclick=()=>{
    document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
    document.querySelectorAll('.page').forEach(x=>x.classList.remove('active'));
    t.classList.add('active'); p.classList.add('active');
    ACTIVE = idx;
  };
  tabs.appendChild(t); pages.appendChild(p);
}

// 內容在建立當下就套用目前單位,故切換單位 = 整個重建
function buildAll(){
  tabs.innerHTML=''; pages.innerHTML='';
  if(!DATA.etfs.length && !DATA.consensus){
    pages.innerHTML='<div class="empty">沒有資料，請先執行 python3 etf_tracker.py</div>';
    return;
  }
  addTab('🧠 經理人在想什麼', renderAnalysis(), false);
  if(DATA.mine) addTab('🎯 我的產業', renderMine(), false);
  if(DATA.etfs.length){
    addTab(`📋 各檔明細 <span class="pill">${DATA.etfs.length} 檔</span>`,
           `<div class="esel" id="esel"></div><div id="etfDetail"></div>`, false);
    const all = document.querySelectorAll('.tab');
    DETAIL_TAB = all[all.length-1];
    paintDetail();
  }
  if(DATA.consensus) addTab('🤝 共同動作', renderConsensus(DATA.consensus), false);
  if(DATA.co) addTab('👥 外資投信共同買超', renderCo(DATA.co), false);
  if(DATA.trust) addTab('🏦 投信買賣超', renderInst(DATA.trust,'投信','🏦'), false);
  if(DATA.foreign) addTab('🌏 外資買賣超', renderInst(DATA.foreign,'外資','🌏'), false);
  const all = document.querySelectorAll('.tab');
  if(all.length){
    if(ACTIVE >= all.length) ACTIVE = 0;
    all[ACTIVE].click();
  }
}

// 單位切換鈕
const unitSw = document.getElementById('unitSw');
function paintUnitSw(){
  unitSw.querySelectorAll('button').forEach(b=>
    b.classList.toggle('on', b.dataset.u === UNIT));
}
unitSw.querySelectorAll('button').forEach(b=>{
  b.onclick = ()=>{
    if(UNIT === b.dataset.u) return;
    UNIT = b.dataset.u;
    localStorage.setItem('etfUnit', UNIT);
    paintUnitSw();
    buildAll();
  };
});

paintUnitSw();
buildAll();
</script>
</body>
</html>"""
