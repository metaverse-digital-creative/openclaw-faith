"""Dependency-free experience prototype; no health or player data is collected."""
from html import escape


def render(temples):
    records = sorted((t for t in temples if t['region'] == '屏東' and t['status'] != 'rejected'), key=lambda t: t['id'])
    tiles = ''.join('<details class="tile"><summary><span aria-hidden="true">◇</span> '
                    + escape(t['name']) + '<small>' + escape(t['status']) + '</small></summary>'
                    + '<p>研究紀錄，非到訪證明或已驗證地點。</p><a href="../temples/'
                    + escape(t['id'], quote=True) + '/index.html">查看文化資料</a></details>' for t in records)
    return '''<style>
.life{max-width:900px;margin:auto}.life input{accent-color:#317451}.life label{display:inline-block;padding:9px 12px;border:1px solid #9baaa0;border-radius:10px;margin:4px;cursor:pointer}.life input:focus-visible+label{outline:3px solid #b88c32}.life .panel,.life .quest{display:none}.life #private:checked~.private,.life #public:checked~.public,.life #rest:checked~.rest,.life #normal:checked~.normal,.life #active:checked~.active{display:block}.life .hero{background:#19392e;color:#f2f4e9;padding:24px;border-radius:16px}.life .hero p{color:#d7e5d9}.life .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;padding:18px;background:#dce9dc;border-radius:16px}.life .tile{background:#f7faf1;color:#173426;border:1px solid #94ac98;border-radius:12px;padding:12px;box-shadow:0 5px 0 #90aa93}.life .tile summary{cursor:pointer;font-weight:bold}.life .tile small{display:block;font-weight:normal;color:#345b44}.life .tile span{color:#317451}.life .tile a{color:#14563c}.life .quest{padding:12px;background:#eef3eb;color:#1d3b2b;border-radius:12px}.life .panel{margin-top:12px}.life fieldset{border:0;padding:0;margin:16px 0}.life legend{font-weight:bold}.life .privacy{font-size:.9rem}.life .eyebrow{letter-spacing:.12em}
</style><section class="life"><div class="hero"><p class="eyebrow">LIFE WORLD / EXPERIENCE PROTOTYPE</p><h1>Life is an adventure.</h1><p>探索、學習、休息，都是自由選擇。</p></div>
<input type="radio" name="view" id="private" checked><label for="private">私人模式</label><input type="radio" name="view" id="public"><label for="public">公開世界</label>
<section class="panel private"><h2>今天想怎麼度過？</h2><p class="privacy">此處只有手動選擇。未連接 Apple Health、未讀取或儲存健康數據，不會上傳選擇。</p><fieldset><legend>探索方式</legend>
<input type="radio" name="pace" id="rest"><label for="rest">慢慢來</label><input type="radio" name="pace" id="normal" checked><label for="normal">自由探索</label><input type="radio" name="pace" id="active"><label for="active">想出去走走</label>
<div class="quest rest"><h3>在家研究或休息</h3><p>閱讀文化故事、整理公開文獻，或者今天不接任務。</p></div><div class="quest normal"><h3>選擇一個感興趣的主題</h3><p>從下方文化紀錄出發，查證來源或與 AI 一起研究。</p></div><div class="quest active"><h3>探索地方文化</h3><p>自行選擇安全、合適的行程，尊重現場規定；無需打卡、距離目標或上傳位置。</p></div></fieldset></section>
<section class="panel public"><h2>共同探索世界</h2><p>公開文化資料不包含健康資訊、個人位置或私人選擇。戰隊、XP、區域影響力尚未接入此原型。</p><p><a href="https://github.com/metaverse-digital-creative/openclaw-faith/issues/11">玩家提案與討論</a></p></section>
<h2>屏東文化區塊</h2><p>''' + str(len(records)) + ''' 筆現有文化紀錄。區塊為示意排列，非地理位置、所有權或實際探索成果。</p><div class="tiles">''' + tiles + '''</div><p class="privacy">此原型以 HTML/CSS 呈現，沒有 Three.js、即時同步、健康評分或遊戲積分。資料隨網站建置更新。</p></section>'''
