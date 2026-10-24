# 可選素材搜尋與授權追蹤

先判斷是否真的需要 sample；完全合成、離線是完整支援的製作路徑。
使用現有 Openverse REST API，不新增 MCP/搜尋服務。匿名可用；若需 token，
從環境變數 `OPENVERSE_ACCESS_TOKEN` 讀取，勿存入 song、原始碼、history 或 Git。
API 規格與配額以[官方即時文件](https://api.openverse.org/v1/)及 response headers 為準；
[Throttling 文件](https://docs.openverse.org/api/reference/authentication_and_throttling.html)。
不將固定「每分鐘幾次」寫成永久保證。

```python
from pathlib import Path
from opusmith.assets import Openverse, candidate_record, download
with Openverse(Path('.cache/openverse')) as api:
    result = api.search('short metal impact', page_size=5)
record = candidate_record(result['results'][0])
# 先實際開啟 source_url、作者頁、license_url，確認對應同一錄音。
# 檢查是原始檔還是 preview、下載條件與是否包含其他權利。
```

搜尋結果是**待確認**候選，不能自動寫成 verified。優先 CC0；CC BY 需作者、來源、
授權版本/URL與修改聲明；BY-SA 等個別審查，本版預設 publish 只允許已確認 CC0/BY。
NC/ND/unknown 預設拒絕。原始來源失效或授權不一致時保留 pending，改合成器繼續。

完成實際核對後填：

```python
record['review'] = {
  'status': 'verified', 'checked_at': '實際 ISO-8601 時間', 'reviewer': '目前 Agent 或使用者',
  'source_license_matches': True,
  'evidence': '核對哪一個原始頁面，哪一項作者/錄音/授權證據；可附本地頁面快照 hash',
}
record['quality_limitations'] = '實際格式、位元率或僅預覽等限制'
downloaded = download(record, song_root, 'assets/impact-original.wav')
```

下載會逐個驗證 redirect（HTTPS、public IP、無 embedded credentials）、限制 bytes、
音訊長度／聲道／取樣率並實際 decode，拒絕偽裝成 WAV 的 HTML。HTTP client 不繼承 proxy env。
這是本地 HTTPS 取得工具，非 DNS-pinning 防護代理；只選可信原始 provider。
API token 只送 Openverse，不會附加到素材下載。
Rate limiting 包含本地節流、TTL cache、429/503 Retry-After、有上限 retry；超過60秒的等待
會回報可恢復錯誤讓 Agent 繼續合成，不在工具中長時間阻塞。沒有無限掃描／批次抓取。

加工使用 `opusmith.audio.process_asset`（crop、pitch、independent time stretch、highpass），
保留回傳 filters；把加工後結果另記錄到 `assets.json`，連結原始 hash，
填入 `modifications`、`used_by_tracks`、`sha256`、`file`。不要覆寫原始 sample。
sample Patch 的相對路徑、實際 hash 與已驗證帳本不符會阻止 publish。
`ASSET_CREDITS.md` 自動輸出 title、creator、source、license/version、下載資訊、修改、位置與品質限制。
尚未使用的候選不要混入發行帳本。完整現成歌曲不可冒充原創；優先 one-shot、foley 或短質地。
