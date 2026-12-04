-- taigi_poj_util.lua
-- taigi_poj 共用小工具：POJ 數字調 → 調符、羅馬字判斷、句子分詞。
-- 不讀任何外部資料檔，載入成本近乎零。

local M = {}

-- ---------------------------------------------------------------
-- 數字調 → POJ 調符
-- ---------------------------------------------------------------
local MARK = {
  ["2"] = "\u{0301}", ["3"] = "\u{0300}", ["5"] = "\u{0302}",
  ["7"] = "\u{0304}", ["8"] = "\u{030D}", ["9"] = "\u{0306}",
}

-- 常見的預組字，讓輸出跟字典裡的寫法（NFC）一致
local PRECOMPOSED = {}
do
  local bases = { "a", "e", "i", "o", "u", "A", "E", "I", "O", "U" }
  local rows = {
    ["\u{0301}"] = { "á", "é", "í", "ó", "ú", "Á", "É", "Í", "Ó", "Ú" },
    ["\u{0300}"] = { "à", "è", "ì", "ò", "ù", "À", "È", "Ì", "Ò", "Ù" },
    ["\u{0302}"] = { "â", "ê", "î", "ô", "û", "Â", "Ê", "Î", "Ô", "Û" },
    ["\u{0304}"] = { "ā", "ē", "ī", "ō", "ū", "Ā", "Ē", "Ī", "Ō", "Ū" },
    ["\u{0306}"] = { "ă", "ĕ", "ĭ", "ŏ", "ŭ", "Ă", "Ĕ", "Ĭ", "Ŏ", "Ŭ" },
  }
  for mark, list in pairs(rows) do
    for i, b in ipairs(bases) do PRECOMPOSED[b .. mark] = list[i] end
  end
  PRECOMPOSED["m\u{0301}"] = "ḿ"; PRECOMPOSED["M\u{0301}"] = "Ḿ"
  PRECOMPOSED["n\u{0301}"] = "ń"; PRECOMPOSED["N\u{0301}"] = "Ń"
  PRECOMPOSED["n\u{0300}"] = "ǹ"; PRECOMPOSED["N\u{0300}"] = "Ǹ"
end

local function mark_index(low)
  local i = low:find("oai", 1, true)
  if i then return i + 1 end
  i = low:find("oa", 1, true)
  if i then
    if low:sub(i + 2, i + 2):match("[nhtpk]") then return i + 1 end
    return i
  end
  i = low:find("oe", 1, true)
  if i then
    if low:sub(i + 2, i + 2) == "h" then return i + 1 end
    return i
  end
  for _, v in ipairs({ "a", "e", "o", "u", "i" }) do
    i = low:find(v, 1, true)
    if i then return i end
  end
  i = low:find("ng", 1, true)
  if i then return i end
  return low:find("m", 1, true)
end

-- "chiah8" → "chia̍h"，"hiann1" → "hiaⁿ"，"choo2" → "chó͘"
function M.syllable(code)
  local b, t = code:match("^([A-Za-z]+)([0-9]?)$")
  if not b then return code end
  local low = b:lower()
  local out = {}
  local idx = MARK[t] and mark_index(low) or nil
  local did_oo = false
  for i = 1, #b do
    local ch = b:sub(i, i)
    local piece = ch
    if i == idx then piece = PRECOMPOSED[ch .. MARK[t]] or (ch .. MARK[t]) end
    -- oo → o͘（第二個 o 變成 U+0358）
    if not did_oo and i > 1 and low:sub(i - 1, i) == "oo" then
      piece = "\u{0358}"; did_oo = true
    end
    out[#out + 1] = piece
  end
  local s = table.concat(out)
  -- 鼻化 nn → ⁿ（只在母音後、字尾或 h 前）
  s = s:gsub("([aeiouAEIOU\128-\255])nn(h?)$", "%1ⁿ%2")
  s = s:gsub("([aeiouAEIOU\128-\255])NN(H?)$", "%1ᴺ%2")
  return s
end

-- "a1 bo2" → "a-bó"；兩個空格（輕聲）→ "--"
function M.word(code)
  local parts, seps = {}, {}
  local rest = code
  for syl, sep in rest:gmatch("(%S+)(%s*)") do
    parts[#parts + 1] = M.syllable(syl)
    seps[#seps + 1] = (#sep >= 2) and "--" or "-"
  end
  local out = {}
  for i, p in ipairs(parts) do
    out[#out + 1] = p
    if i < #parts then out[#out + 1] = seps[i] end
  end
  return table.concat(out)
end

-- 判斷一個字串看起來是不是 Rime 的拼音碼（spelling hints）
function M.is_code(s)
  return s ~= nil and s ~= "" and s:match("^[A-Za-z0-9 ]+$") ~= nil
end

-- ---------------------------------------------------------------
-- 羅馬字 / 漢字判斷
-- ---------------------------------------------------------------
function M.is_roman_cp(cp)
  return (cp >= 0x41 and cp <= 0x5A) or (cp >= 0x61 and cp <= 0x7A)
      or (cp >= 0xC0 and cp <= 0x24F) or (cp >= 0x300 and cp <= 0x36F)
      or (cp >= 0x1E00 and cp <= 0x1EFF) or cp == 0x207F or cp == 0x1D3A
end

function M.first_cp(s)
  if s == nil or s == "" then return nil end
  local ok, cp = pcall(utf8.codepoint, s, 1)
  if ok then return cp end
  return nil
end

function M.last_cp(s)
  if s == nil or s == "" then return nil end
  local last
  local ok = pcall(function() for _, c in utf8.codes(s) do last = c end end)
  if ok then return last end
  return nil
end

function M.has_han(s)
  local found = false
  pcall(function()
    for _, c in utf8.codes(s) do
      if (c >= 0x3400 and c <= 0x9FFF) or (c >= 0x20000 and c <= 0x3FFFF) then
        found = true; return
      end
    end
  end)
  return found
end

-- ---------------------------------------------------------------
-- 句子分詞：Rime 自動組句時把詞直接黏在一起（at-at + ka → at-atka）。
-- 用候選的拼音碼逐音節對回文字，詞與詞交界（中間沒有 - 或空格）補一個空格。
-- 對不上（例如句中有漢字）就原樣返回。
-- ---------------------------------------------------------------
local BASE = {}
do
  local groups = {
    a = "áàâāăǎ", e = "éèêēĕě", i = "íìîīĭǐ", o = "óòôōŏǒő", u = "úùûūŭǔű",
    m = "ḿ", n = "ńǹ",
    A = "ÁÀÂĀĂǍ", E = "ÉÈÊĒĔĚ", I = "ÍÌÎĪĬǏ", O = "ÓÒÔŌŎǑŐ", U = "ÚÙÛŪŬǓŰ",
    M = "Ḿ", N = "ŃǸ",
  }
  for base, list in pairs(groups) do
    for _, c in utf8.codes(list) do BASE[c] = base:lower() end
  end
  BASE[0x207F] = "nn"; BASE[0x1D3A] = "nn"; BASE[0x0358] = "o"
end

local function norm_cp(c)
  if BASE[c] then return BASE[c] end
  if c >= 0x300 and c <= 0x36F then return "" end
  if c < 0x80 then return string.char(c):lower() end
  return nil -- 非羅馬字
end

-- 對不上拼音碼時的保守補法（例如句中夾了俗諺）：
-- 「小寫/調符字母 + 大寫字母」與「句末標點 + 字母」之間補空格
function M.space_fallback(text)
  local s = text:gsub("([a-z\128-\255])([A-Z])", "%1 %2")
  s = s:gsub("([%.,!%?;:])(%a)", "%1 %2")
  return s
end

-- 依拼音碼把黏在一起的句子切回一個一個詞。
-- 回傳 { {text=, code=}, ... }；對不上（有漢字、碼不合）回傳 nil。
-- 只在「沒有 - 或空格」的交界切開，字典詞本身的寫法不動。
function M.split_words(text, code)
  local cps = {}
  local ok = pcall(function() for _, c in utf8.codes(text) do cps[#cps + 1] = c end end)
  if not ok then return nil end
  local norm, owner = {}, {}
  for i, c in ipairs(cps) do
    local n = norm_cp(c)
    if n == nil then return nil end
    for k = 1, #n do norm[#norm + 1] = n:sub(k, k); owner[#owner + 1] = i end
  end
  local raw, syls = {}, {}
  for s in code:gmatch("%S+") do
    local b = s:gsub("%d", ""):lower()
    if b ~= "" then syls[#syls + 1] = b; raw[#raw + 1] = s end
  end
  if #syls == 0 then return nil end
  local j = 1
  local starts = {}   -- 每個詞開始的碼位與音節序號
  for k, s in ipairs(syls) do
    local sep = false
    while norm[j] and not norm[j]:match("%a") do sep = true; j = j + 1 end
    for q = 1, #s do
      if norm[j + q - 1] ~= s:sub(q, q) then return nil end
    end
    if k == 1 or not sep then starts[#starts + 1] = { cp = (k == 1) and 1 or owner[j], syl = k } end
    j = j + #s
  end
  local words = {}
  for w, st in ipairs(starts) do
    local nx = starts[w + 1]
    local cp_end = nx and (nx.cp - 1) or #cps
    local syl_end = nx and (nx.syl - 1) or #raw
    local t = {}
    for i = st.cp, cp_end do t[#t + 1] = utf8.char(cps[i]) end
    local c = {}
    for i = st.syl, syl_end do c[#c + 1] = raw[i] end
    words[#words + 1] = { text = table.concat(t), code = table.concat(c, " ") }
  end
  return words
end

function M.space_sentence(text, code)
  local words = M.split_words(text, code)
  if words == nil then
    if M.has_han(text) then return text end
    return M.space_fallback(text)
  end
  local t = {}
  for _, w in ipairs(words) do t[#t + 1] = w.text end
  return table.concat(t, " ")
end

-- 解析 taigi_poj_hanji 反查結果："01=lúr 00=lí" → { "lí", "lúr" }
-- （Rime 會把結果照字母排序，序號前綴用來還原原本的先後）
function M.parse_list(r)
  local items = {}
  for tok in (r or ""):gmatch("%S+") do
    -- 沒有序號的是主字典本身的單字拼音碼（例如 hiann1），不是對照資料，略過
    local n, v = tok:match("^(%d%d)=(.*)$")
    if n then items[#items + 1] = { tonumber(n), (v:gsub("_", " ")) } end
  end
  table.sort(items, function(a, b) return a[1] < b[1] end)
  local out = {}
  for _, it in ipairs(items) do out[#out + 1] = it[2] end
  return out
end

-- ---------------------------------------------------------------
-- 大小寫：取代 giku 裡 A-kong／A-KONG 那些重複詞條
-- ---------------------------------------------------------------
local UPPER = {}
do
  local lo = "áàâāăǎéèêēĕěíìîīĭǐóòôōŏǒőúùûūŭǔűḿńǹⁿ"
  local up = "ÁÀÂĀĂǍÉÈÊĒĔĚÍÌÎĪĬǏÓÒÔŌŎǑŐÚÙÛŪŬǓŰḾŃǸᴺ"
  local a, b = {}, {}
  for _, c in utf8.codes(lo) do a[#a + 1] = c end
  for _, c in utf8.codes(up) do b[#b + 1] = c end
  for i = 1, #a do UPPER[a[i]] = b[i] end
end

local function upper_cp(c)
  if c >= 0x61 and c <= 0x7A then return c - 32 end
  return UPPER[c] or c
end

function M.upper(s)
  local out = {}
  local ok = pcall(function() for _, c in utf8.codes(s) do out[#out + 1] = utf8.char(upper_cp(c)) end end)
  if not ok then return s end
  return table.concat(out)
end

-- 第一個羅馬字母變大寫（前面的空格保留）
function M.cap_first(s)
  local out, done = {}, false
  local ok = pcall(function()
    for _, c in utf8.codes(s) do
      if not done and M.is_roman_cp(c) and not (c >= 0x300 and c <= 0x36F) then
        c = upper_cp(c); done = true
      end
      out[#out + 1] = utf8.char(c)
    end
  end)
  if not ok then return s end
  return table.concat(out)
end

-- 拼音碼 → 對照表的鍵（"A2 si7" → "a2_si7"）
function M.code_key(code)
  local parts = {}
  for s in code:lower():gmatch("%S+") do parts[#parts + 1] = s end
  return table.concat(parts, "_")
end

-- 組字區 preedit（例如 "a at k"）裡若有只剩聲母的音節，就是首字母簡拼
function M.has_abbrev_syllable(preedit)
  if preedit == nil then return false end
  for tok in preedit:gmatch("[^%s%-']+") do
    local t = tok:gsub("%d", ""):lower()
    -- 沒有母音、也不是 tńg／sng／hm 這類 ng、m 成音節的，才算只打了聲母
    if t ~= "" and not t:find("[aeiou\128-\255]") and not t:find("ngh?$") and not t:find("mh?$") then
      return true
    end
  end
  return false
end

-- 3.0：候選把 kh／ph／th／chh／ch／ng 拆成兩個簡拼（k＋h…）時回傳 true。
-- 例：打 kh，「k＋h」的 kiaⁿ-hiâⁿ 不該排在 khì 前面。
local function bare(t) return t ~= "" and not t:find("[aeiou\128-\255]") end
function M.splits_digraph(preedit)
  if preedit == nil then return false end
  local toks = {}
  for tok in preedit:gmatch("[^%s%-']+") do toks[#toks + 1] = tok:gsub("%d", ""):lower() end
  for i = 1, #toks - 1 do
    local a, b = toks[i], toks[i + 1]
    if bare(a) then
      if (a == "k" or a == "p" or a == "t" or a == "c" or a == "ch") and b:sub(1, 1) == "h" then return true end
      if a == "n" and b:sub(1, 1) == "g" then return true end
    end
  end
  return false
end

return M
