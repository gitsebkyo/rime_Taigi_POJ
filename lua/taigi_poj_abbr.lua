-- taigi_poj_abbr.lua（3.7）
-- 簡拼／混打專用的翻譯器：用白話字語料的詞頻與「詞接詞」頻率，替有簡拼的輸入挑整句。
--
--   gbk        → góa beh khì
--   goabk      → góa beh khì（已經打全的 goa 當線索）
--   chiahpbbo  → chia̍h-pá bô
--
-- 什麼時候出字：輸入沒辦法整串切成完整音節（= 一定有簡拼）才出字；
-- 能整串切成完整音節的（全拼，或剛好像全拼的簡拼，例如 tie）交給原本的字典，
-- 所以全拼、帶調打法完全不受影響。
-- 罕用詞（語料出現不到 min_abbr 次）只能全拼打出來，不會被簡拼硬湊進句子。
-- 選了這裡的整句會記進使用者詞庫，跟原本字典的學習接在一起。
--
-- 資料檔：taigi_poj_abbr.txt（放在 Rime 使用者資料夾），由 tools_3.7/build_abbr.py 產生。
-- 資料整行存成字串、用到才拆，記憶體用量小，也不拖慢其他 Lua 濾鏡。
--
-- schema 設定（都可省略）：
--   taigi_poj_abbr:
--     max_cands: 3        # 最多給幾個整句
--     min_abbr: 2         # 詞在語料至少出現幾次才能用簡拼打
--     beam: 10
--     cap: 40             # 每種簡拼組合最多看幾個詞（照語料次數）
--     abbr_penalty: -1.0  # 每個簡拼音節扣的分（越小越保守）
--     lambda: 0.85        # 詞接詞頻率的比重

local U = require("taigi_poj_util")

local INIT = {}
for _, x in ipairs({ "b", "c", "ch", "chh", "g", "h", "j", "k", "kh", "l", "m", "n", "ng",
  "p", "ph", "s", "t", "th", "a", "e", "i", "o", "u" }) do INIT[x] = true end

local function initial_of(b)
  for _, p in ipairs({ "chh", "ch", "th", "ph", "kh", "ng" }) do
    if b:sub(1, #p) == p then return p end
  end
  return b:sub(1, 1)
end

-- ---------------------------------------------------------------
-- 資料（整個輸入法程序只讀一次）
-- ---------------------------------------------------------------
local DATA = nil

local function load_data()
  if DATA then return DATA end
  local D = { idx = {}, pre = {}, syl = {}, bi = {}, N = 1, ok = false,
    words = {}, nwords = 0, succ = {}, nsucc = 0 }
  DATA = D
  local f = io.open(rime_api.get_user_data_dir() .. "/taigi_poj_abbr.txt", "r")
  if not f then f = io.open(rime_api.get_shared_data_dir() .. "/taigi_poj_abbr.txt", "r") end
  if not f then return D end
  for line in f:lines() do
    local tag = line:sub(1, 1)
    if tag == "K" then
      local k, rest = line:match("^K\t([^\t]+)\t(.*)$")
      if k then
        D.idx[k] = rest
        for i = 1, #k do D.pre[k:sub(1, i)] = true end
      end
    elseif tag == "B" then
      local a, rest = line:match("^B\t([^\t]+)\t(.*)$")
      if a then D.bi[a] = rest end
    elseif tag == "S" then
      for s in line:sub(3):gmatch("%S+") do D.syl[s] = true end
    elseif tag == "N" then
      D.N = tonumber(line:match("^N\t(%d+)")) or 1
    end
  end
  f:close()
  D.ok = next(D.idx) ~= nil
  return D
end

-- 拆開一個首字母鍵底下的詞（有快取，太多就清掉）
local function bucket(D, k)
  local l = D.words[k]
  if l then return l end
  local s = D.idx[k]
  if not s then return nil end
  l = {}
  for e in s:gmatch("[^;]+") do
    local code, cnt, lu, text = e:match("^([^|]+)|([^|]+)|([^|]+)|(.*)$")
    if code then
      local bases = {}
      for x in code:gmatch("%S+") do bases[#bases + 1] = (x:gsub("%d", "")) end
      l[#l + 1] = { code = code, bases = bases, cnt = tonumber(cnt), lu = tonumber(lu),
        text = (text ~= "" and text or nil) }
    end
  end
  if D.nwords > 400 then D.words = {}; D.nwords = 0 end
  D.words[k] = l; D.nwords = D.nwords + 1
  return l
end

-- 某個詞後面接什麼詞、接幾次（有快取）
local function successors(D, code)
  local t = D.succ[code]
  if t then return t end
  t = {}
  local s = D.bi[code]
  if s then
    for c, n in s:gmatch("([^=;]+)=(%d+)") do t[c] = tonumber(n) end
  end
  if D.nsucc > 300 then D.succ = {}; D.nsucc = 0 end
  D.succ[code] = t; D.nsucc = D.nsucc + 1
  return t
end

-- ---------------------------------------------------------------
-- 解碼
-- ---------------------------------------------------------------

-- 臺羅拼法 → POJ（跟 schema 的 derive 規則對應：ts→ch、ua→oa、ue→oe、ing→eng、ik→ek）
local function tl_norm(t)
  local x = t:gsub("^ts", "ch"):gsub("ua", "oa"):gsub("ue", "oe"):gsub("ing$", "eng"):gsub("ik$", "ek")
  return x
end

-- 輸入從 i 開始能切出的音節片段：{ j=下一個位置, kind="F"(全拼)/"A"(簡拼), t=字母 }
local function pieces_at(D, inp, i)
  local out = {}
  for j = i, math.min(#inp, i + 6) do
    local t = inp:sub(i, j)
    if D.syl[t] then out[#out + 1] = { j = j + 1, kind = "F", t = t }
    else
      local x = tl_norm(t)
      if x ~= t and D.syl[x] then out[#out + 1] = { j = j + 1, kind = "F", t = x } end
    end
    if INIT[t] then out[#out + 1] = { j = j + 1, kind = "A", t = t } end
  end
  return out
end

-- 整串能不能只用完整音節切完：可以的話當作全拼，交給原本的字典（全拼不受影響）
local function full_parsable(D, inp)
  local n = #inp
  local ok = { [1] = true }
  for i = 1, n do
    if ok[i] then
      for j = i, math.min(n, i + 6) do
        local t = inp:sub(i, j)
        if D.syl[t] or D.syl[tl_norm(t)] then ok[j + 1] = true end
      end
    end
  end
  return ok[n + 1] == true
end

local function match_word(w, ps)
  local bases = w.bases
  if #bases ~= #ps then return false end
  for k = 1, #ps do
    local p, b = ps[k], bases[k]
    if p.kind == "F" then
      if b ~= p.t then return false end
    else
      if not (b:sub(1, 1) == p.t or initial_of(b) == p.t) then return false end
    end
  end
  return true
end

local function words_from(D, env, i, P)
  local res = {}
  local cap, minab = env.cap, env.min_abbr
  local ps = {}
  local function dfs(pos, key)
    for _, p in ipairs(P[pos] or {}) do
      local k2 = key .. p.t:sub(1, 1)
      if D.pre[k2] then
        ps[#ps + 1] = p
        local na = 0
        for _, q in ipairs(ps) do if q.kind == "A" then na = na + 1 end end
        local l = bucket(D, k2)
        if l then
          local got = 0
          for _, w in ipairs(l) do
            -- 詞照語料次數排好：次數不夠的後面都不夠，簡拼到這裡停
            if na > 0 and w.cnt < minab then break end
            if match_word(w, ps) then
              res[#res + 1] = { j = p.j, w = w, na = na }
              got = got + 1
              if got >= cap then break end
            end
          end
        end
        if #ps < 6 then dfs(p.j, k2) end
        ps[#ps] = nil
      end
    end
  end
  dfs(i, "")
  return res
end

local function logp(D, env, prev, w)
  if not prev or prev.cnt == 0 then return w.lu end
  local b = successors(D, prev.code)[w.code] or 0
  local L = env.lambda
  return math.log(L * b / prev.cnt + (1 - L) * math.exp(w.lu))
end

local function decode(D, env, inp)
  local n = #inp
  local P = {}
  for i = 1, n do P[i] = pieces_at(D, inp, i) end
  local beams = {}
  for i = 1, n + 1 do beams[i] = {} end
  beams[1] = { { sc = 0, na = 0 } }
  local bysc = function(a, b) return a.sc > b.sc end
  for i = 1, n do
    local bm = beams[i]
    if #bm > 0 then
      table.sort(bm, bysc)
      for k = #bm, env.beam + 1, -1 do bm[k] = nil end
      local W = words_from(D, env, i, P)
      for _, h in ipairs(bm) do
        for _, x in ipairs(W) do
          local nb = beams[x.j]
          nb[#nb + 1] = { sc = h.sc + logp(D, env, h.w, x.w) + x.na * env.pabbr,
            w = x.w, back = h, na = h.na + x.na }
        end
      end
    end
  end
  local fin = beams[n + 1]
  table.sort(fin, bysc)
  return fin
end

local function path_of(h)
  local p = {}
  while h and h.w do table.insert(p, 1, h.w); h = h.back end
  return p
end

-- ---------------------------------------------------------------
-- 翻譯器
-- ---------------------------------------------------------------
local M = {}

function M.init(env)
  local cfg = env.engine.schema.config
  local ns = "taigi_poj_abbr"
  env.max_cands = cfg:get_int(ns .. "/max_cands") or 3
  env.min_abbr = cfg:get_int(ns .. "/min_abbr") or 2
  env.beam = cfg:get_int(ns .. "/beam") or 10
  env.cap = cfg:get_int(ns .. "/cap") or 40
  env.pabbr = cfg:get_double(ns .. "/abbr_penalty") or -1.0
  env.lambda = cfg:get_double(ns .. "/lambda") or 0.85
  env.D = load_data()
  -- 選了這裡的整句時記進使用者詞庫
  local ok, mem = pcall(Memory, env.engine, env.engine.schema)
  if ok and mem then
    env.mem = mem
    env.commit_conn = env.engine.context.commit_notifier:connect(function(ctx)
      pcall(function()
        local c = ctx:get_selected_candidate()
        if not c then return end
        local g = c:get_genuine()
        if g.type ~= "abbr_sentence" and g.type ~= "abbr_alt" then return end
        local code = env.last_code and env.last_code[g.text]
        if not code then return end
        local e = DictEntry()
        e.text = g.text
        e.custom_code = code .. " "
        env.mem:update_userdict(e, 1, "")
      end)
    end)
  end
end

function M.fini(env)
  if env.commit_conn then env.commit_conn:disconnect() end
end

function M.func(input, seg, env)
  local D = env.D
  if not D or not D.ok then return end
  if not seg:has_tag("abc") then return end
  if #input < 2 or #input > 40 then return end
  -- 有數字（聲調）、萬用字元、分隔符號的交給原本的字典
  if input:find("[^A-Za-z]") then return end
  local inp = input:lower()
  if full_parsable(D, inp) then return end
  local fin = decode(D, env, inp)
  if not fin[1] then return end
  -- 最可能的結果只是一個詞：單詞交給原本的字典（字典權重對單詞比較準），
  -- 這裡只補一個多詞的整句，標成 abbr_alt，由 taigi_poj_filter 排在字典第一個候選後面。
  local single = not (fin[1].back and fin[1].back.w)
  -- 兩個音節以內的短輸入也一樣（多半是在打一個詞）
  if not single then
    local nsyl = 0
    for _, w in ipairs(path_of(fin[1])) do nsyl = nsyl + #w.bases end
    if nsyl <= 2 then single = true end
  end
  local ctype = single and "abbr_alt" or "abbr_sentence"
  env.last_code = {}
  local seen, k = {}, 0
  for _, h in ipairs(fin) do
    if h.na > 0 and not (single and not (h.back and h.back.w)) then
      local texts, codes = {}, {}
      for _, w in ipairs(path_of(h)) do
        texts[#texts + 1] = w.text or U.word(w.code)
        codes[#codes + 1] = w.code
      end
      -- 詞跟詞直接接起來：taigi_poj_filter 會照拼音碼補空格，漢字模式也能逐詞轉換
      local text = table.concat(texts)
      if not seen[text] then
        seen[text] = true
        local code = table.concat(codes, " ")
        env.last_code[text] = code
        local c = Candidate(ctype, seg.start, seg._end, text, code)
        c.quality = 1000 - k
        yield(c)
        k = k + 1
        if k >= (single and 1 or env.max_cands) then break end
      end
    end
  end
end

return M
