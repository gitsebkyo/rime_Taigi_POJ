-- taigi_poj_filter.lua
-- 掛法：engine/filters 裡的 lua_filter@*taigi_poj_filter（放在 poj_case_filter 前面）
--
-- 做四件事：
--   1. 整句候選補空格：Rime 組句時詞跟詞直接黏住（at-at + ka → at-atka），
--      這裡依拼音碼在詞的交界補空格 → "at-at ka"。
--   2. 逐段選字補空格：選了前一段（例如 góa）再選下一段（beh khì），
--      下一段開頭自動加空格，上屏變成 "góa beh khì"，不會黏成 "góabeh khì"。
--   3. 首字母打錯時不讓「硬拼出來的句子」排第一：句子裡如果有只剩聲母的
--      音節（簡拼），把它往後移一位，第一候選改回最長的真詞。
--   4. 漢字／POJ 輸出切換（開關 hanji_output，Ctrl+Shift+H 或 F4 選單）：
--        POJ 模式：候選一律是 POJ，註解是同音的漢字寫法 → a-bó (阿母)
--        漢字模式：候選一律是漢字，註解是 POJ            → 阿母 (a-bó)
--      同一個音的 POJ 與漢字只留一個候選；查不到漢字寫法的照樣出 POJ。
--      整句也會逐詞轉換。對照來源是主字典最後面自動產生的對照索引。
--      show_code: true 會在註解後面再附上 a1 bo2 這種數字碼。

local U = require("taigi_poj_util")

local M = {}

function M.init(env)
  local cfg = env.engine.schema.config
  local ns = env.name_space:gsub("^%*", "")
  env.show_code = cfg:get_bool(ns .. "/show_code") or false
  env.demote = true
  local d = cfg:get_bool(ns .. "/demote_abbrev_sentence")
  if d == false then env.demote = false end
  env.option = cfg:get_string(ns .. "/option_name") or "hanji_output"
  env.max_hanji = cfg:get_int(ns .. "/max_hanji") or 4   -- 漢字模式：一個 POJ 詞最多展開幾個同音漢字
  env.rdb = ReverseLookup("taigi_poj")
  -- 3.5.2：學習記錄裡「漢字＋羅馬字」黏在一起的詞（例：遺kóng）不顯示。
  -- 這種詞是以前在漢字模式逐段選字時，Rime 把字典原始寫法（遺 + kóng）合併記下來的，不是你要的寫法。
  env.hide_mixed = {}
  for t in (cfg:get_string(ns .. "/hide_mixed_types") or "user_phrase sentence"):gmatch("[%w_]+") do
    env.hide_mixed[t] = true
  end
end

local function is_mixed_junk(env, cand)
  if not env.hide_mixed[cand.type] then return false end
  local t = cand.text
  return U.has_han(t) and t:find("%a") ~= nil
end

-- 把「遺kóng」依拼音碼改回純 POJ「i kóng」，後面照一般候選處理（漢字模式會變成「伊講」）。
-- 只處理「漢字一字一音節＋最多一段羅馬字」的情形；其他回傳 nil（整個不顯示）。
local function repair_mixed(cand)
  local code = U.is_code(cand.comment) and cand.comment or nil
  if not code then return nil end
  local syls = {}
  for x in code:gmatch("%S+") do syls[#syls + 1] = x end
  local toks = {}   -- { {han=true, ch=} | {han=false, s=} }
  local ok = pcall(function()
    for _, c in utf8.codes(cand.text) do
      local ch = utf8.char(c)
      if U.has_han(ch) then toks[#toks + 1] = { han = true, ch = ch }
      elseif #toks > 0 and not toks[#toks].han then toks[#toks].s = toks[#toks].s .. ch
      else toks[#toks + 1] = { han = false, s = ch } end
    end
  end)
  if not ok then return nil end
  local nhan, nrom = 0, 0
  for _, t in ipairs(toks) do if t.han then nhan = nhan + 1 else nrom = nrom + 1 end end
  if nrom > 1 or nhan >= #syls then return nil end
  local rom_n = #syls - nhan
  local parts, j = {}, 1
  for _, t in ipairs(toks) do
    if t.han then
      parts[#parts + 1] = U.syllable(syls[j]); j = j + 1
    else
      local s = t.s:gsub("^[%s%-]+", ""):gsub("[%s%-]+$", "")
      parts[#parts + 1] = s; j = j + rom_n
    end
  end
  -- 不加空格：split_words 只在沒有分隔符號的交界切詞，空格由後面的 space_sentence 補
  return ShadowCandidate(cand, "sentence", table.concat(parts), code)
end

-- 查對照表：prefix "@" = 拼音碼→漢字，"#" = 拼音碼→POJ
local function lookup(env, prefix, code)
  local list = {}
  if not env.rdb then return list end
  local r = env.rdb:lookup(prefix .. U.code_key(code)) or ""
  return U.parse_list(r)
end

local function join_mixed(parts)
  -- 漢字接漢字不加空格；只要有一邊是羅馬字就加空格
  local out = ""
  for i, p in ipairs(parts) do
    if i > 1 then
      local a, b = U.last_cp(out), U.first_cp(p)
      if (a and U.is_roman_cp(a)) or (b and U.is_roman_cp(b)) then out = out .. " " end
    end
    out = out .. p
  end
  return out
end

-- 一段拼音碼找不到整段漢字時，逐音節做「最長比對」：
-- beh4 khi3 查不到 → 欲 + 去；查不到漢字的音節保留 POJ。回傳片段清單與是否有轉到。
local function greedy_hanji(env, code, text)
  local syls = {}
  for x in code:gmatch("%S+") do syls[#syls + 1] = x end
  local parts, hit, i = {}, false, 1
  while i <= #syls do
    local found
    for j = math.min(#syls, i + 5), i, -1 do
      local hz = lookup(env, "@", table.concat(syls, " ", i, j))[1]
      if hz then found = { hz, j }; break end
    end
    if found then
      parts[#parts + 1] = found[1]; hit = true; i = found[2] + 1
    else
      parts[#parts + 1] = U.syllable(syls[i]); i = i + 1
    end
  end
  return parts, hit
end

-- 整句逐詞轉漢字；回傳轉換後文字與是否真的有轉到
local function sentence_to_hanji(env, text, code)
  local words = U.split_words(text, code)
  if not words then return nil end
  local parts, hit = {}, false
  for _, w in ipairs(words) do
    local hz = lookup(env, "@", w.code)[1]
    if hz then
      hit = true; parts[#parts + 1] = hz
    elseif w.code:find("%S%s+%S") then
      -- 3.5.3：多音節詞（例如語料詞組 beh khì）沒有整段漢字，就逐段最長比對
      local ps, h = greedy_hanji(env, w.code, w.text)
      if h then
        hit = true
        for _, x in ipairs(ps) do parts[#parts + 1] = x end
      else
        parts[#parts + 1] = w.text
      end
    else
      parts[#parts + 1] = w.text
    end
  end
  if not hit then return nil end
  return join_mixed(parts)
end

local function paren(s)
  if s == nil or s == "" then return "" end
  return "(" .. s .. ")"
end

-- 前一段已確認的文字是否以羅馬字結尾
local function prev_is_roman(env, cand_start)
  if cand_start == 0 then return false end
  local ok, res = pcall(function()
    local comp = env.engine.context.composition
    local segs = comp:toSegmentation():get_segments()
    for i = #segs, 1, -1 do
      local seg = segs[i]
      if seg._end <= cand_start then
        local sel = seg:get_selected_candidate()
        if sel then
          local cp = U.last_cp(sel.text)
          return cp ~= nil and U.is_roman_cp(cp)
        end
        return false
      end
    end
    return false
  end)
  return ok and res or false
end

-- 依你打的大小寫決定輸出：Abo → A-bó，ABO → A-BÓ
local function case_of(env, cand)
  local inp = env.engine.context.input:sub(cand.start + 1, cand._end)
  local letters = inp:gsub("[^%a]", "")
  if letters == "" or not letters:sub(1, 1):match("%u") then return nil end
  if #letters >= 2 and not letters:find("%l") then return "upper" end
  return "cap"
end

local function apply_case(text, mode)
  if mode == "upper" then return U.upper(text) end
  if mode == "cap" then return U.cap_first(text) end
  return text
end

local function shadow(cand, text, comment)
  if text == cand.text then
    if comment ~= cand.comment then cand.comment = comment end
    return cand
  end
  -- ShadowCandidate 的註解若是空字串會沿用原候選的註解（數字碼），所以先清掉原註解
  pcall(function() cand.comment = comment end)
  return ShadowCandidate(cand, cand.type, text, comment)
end

-- 回傳要輸出的候選清單（漢字模式下一個 POJ 詞可能展開成好幾個同音漢字）
local function process(cand, env, need_space, hanji)
  local text = cand.text
  local code = U.is_code(cand.comment) and cand.comment or nil
  local outs = {}   -- { {text, comment}, ... }

  if code then
    local multi = code:find("%S%s+%S") ~= nil
    local is_han = U.has_han(text)
    local poj = text
    if not is_han and multi then poj = U.space_sentence(text, code) end
    if not is_han then poj = apply_case(poj, case_of(env, cand)) end
    if hanji then
      if is_han then
        outs[1] = { text, paren(lookup(env, "#", code)[1] or U.word(code)) }
      else
        local hz = lookup(env, "@", code)
        if #hz == 0 and multi then
          local s = sentence_to_hanji(env, text, code)
          if s then hz = { s } end
        end
        if #hz > 0 then
          for i = 1, math.min(#hz, env.max_hanji) do outs[#outs + 1] = { hz[i], paren(poj) } end
        else
          outs[1] = { poj, "" }
        end
      end
    else
      if is_han then
        local pj = lookup(env, "#", code)[1] or U.word(code)
        outs[1] = { apply_case(pj, case_of(env, cand)), paren(text) }
      else
        local hz = lookup(env, "@", code)
        local cm = ""
        if #hz > 0 then
          cm = paren(table.concat({ hz[1], hz[2], hz[3] }, "／"))
        elseif multi then
          cm = paren(sentence_to_hanji(env, text, code))
        end
        outs[1] = { poj, cm }
      end
    end
    if env.show_code then
      for _, o in ipairs(outs) do o[2] = o[2] .. " " .. code end
    end
  elseif cand.type == "sentence" then
    outs[1] = { U.space_fallback(text), cand.comment }
  else
    outs[1] = { text, cand.comment }
  end

  local res = {}
  for i, o in ipairs(outs) do
    local t = o[1]
    if need_space then
      local cp = U.first_cp(t)
      if cp and U.is_roman_cp(cp) then t = " " .. t end
    end
    if i == 1 then
      res[1] = shadow(cand, t, o[2])
    else
      res[#res + 1] = ShadowCandidate(cand, cand.type, t, o[2])
    end
  end
  return res
end

-- 3.7：簡拼翻譯器（taigi_poj_abbr）的整句排第一，但你自己學過的整詞／整句（使用者詞庫）優先：
-- 前 30 個候選裡若有跟它一樣長、來自使用者詞庫的，提到最前面。
-- 簡拼翻譯器判斷「只是一個詞」時給的整句（abbr_alt）排在字典第一個候選後面。
local function user_first(input)
  local buf = {}
  local f, st, ctl = input:iter()
  while #buf < 30 do
    local c = f(st, ctl)
    if c == nil then break end
    buf[#buf + 1] = c
  end
  if buf[1] and buf[1].type == "abbr_alt" then
    local alts, rest = {}, {}
    for _, c in ipairs(buf) do
      if c.type == "abbr_alt" and #rest == 0 then alts[#alts + 1] = c else rest[#rest + 1] = c end
    end
    if #rest > 0 then
      buf = { rest[1] }
      for _, c in ipairs(alts) do buf[#buf + 1] = c end
      for k = 2, #rest do buf[#buf + 1] = rest[k] end
    end
  elseif buf[1] and buf[1].type == "abbr_sentence" then
    for i = 2, #buf do
      local c = buf[i]
      if c.type == "user_phrase" and c._end == buf[1]._end then
        table.remove(buf, i); table.insert(buf, 1, c); break
      end
    end
  end
  local i = 0
  return function()
    i = i + 1
    if i <= #buf then return buf[i] end
    return f(st, ctl)
  end
end

function M.func(input, env)
  local need_space = nil
  local held = nil
  local yielded = 0
  local hanji = env.engine.context:get_option(env.option) or false
  local seen = {}
  -- 3.0：前 40 個候選裡，把「拆開 kh／ph／th／ch／ng」的切法移到後面（其餘順序不變）
  local late = {}
  local deferred = {}
  local scanned = 0
  local function emit(c)
    if env.demote and yielded == 0 and held == nil and c.type == "sentence"
        and U.has_abbrev_syllable(c.preedit) then
      held = c
    else
      yield(c)
      yielded = yielded + 1
      if held then yield(held); held = nil end
    end
  end
  for cand in user_first(input) do
    -- 3.5.3：漢字模式下，學習記錄裡的單一漢字（例如以前選過的「遺」）不搶在
    -- 語料排序的首選（伊）前面：先擱著，等下一個候選展開完再放出來（重複的會被去掉）。
    if hanji and cand.type == "user_phrase" and U.is_code(cand.comment)
        and not cand.comment:find("%s") and U.has_han(cand.text) then
      local top = lookup(env, "@", cand.comment)[1]
      if top and top ~= cand.text then
        deferred[#deferred + 1] = cand
        goto continue
      end
    end
    if is_mixed_junk(env, cand) then
      -- 改不回來（例如中間夾了兩段以上羅馬字）就照原樣顯示，不丟掉
      cand = repair_mixed(cand) or cand
    end
    if need_space == nil then need_space = prev_is_roman(env, cand.start) end
    scanned = scanned + 1
    if scanned == 41 then
      for _, c in ipairs(late) do emit(c) end
      late = {}
    end
    for _, c in ipairs(process(cand, env, need_space, hanji)) do
      -- 同音的 POJ／漢字轉換後會變成同一個字，只留第一個
      local key = c.text .. "\t" .. c._end
      if not seen[key] then
        seen[key] = true
        if scanned <= 40 and U.splits_digraph(cand.preedit) then
          late[#late + 1] = c
        else
          emit(c)
        end
      end
    end
    if #deferred > 0 and yielded > 0 then
      for _, d in ipairs(deferred) do
        for _, c in ipairs(process(d, env, need_space, hanji)) do
          local key = c.text .. "\t" .. c._end
          if not seen[key] then seen[key] = true; emit(c) end
        end
      end
      deferred = {}
    end
    ::continue::
  end
  for _, c in ipairs(late) do emit(c) end
  for _, d in ipairs(deferred) do
    for _, c in ipairs(process(d, env, need_space, hanji)) do
      local key = c.text .. "\t" .. c._end
      if not seen[key] then seen[key] = true; emit(c) end
    end
  end
  if held then yield(held) end
end

return M
