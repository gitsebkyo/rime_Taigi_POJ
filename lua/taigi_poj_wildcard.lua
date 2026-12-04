-- taigi_poj_wildcard.lua：萬用字元 ? 的檢查（3.3）
-- 掛法：engine/filters 裡的 lua_filter@*taigi_poj_wildcard（放在 taigi_poj_filter 前面）
--
-- ? 本身由 speller 的拼寫規則處理（? 是每個音節的簡拼），這裡只做一件事：
-- 輸入裡有 ? 時，把「? 以外的字母沒照你打的」候選拿掉。例如 chia?pa 不收把 pa 拆成 p＋a 的切法。
-- 沒有 ? 的輸入完全不經過這裡的檢查。

local M = {}

local function fits(code, pattern)
  if not code or not code:match("^[%a%d ]+$") then return false end
  local syls = {}
  for x in code:gmatch("%S+") do syls[#syls + 1] = (x:gsub("%d", "")):lower() end
  local pat = pattern:lower():gsub("[%d%-' ]", "")
  local function go(si, pi)
    if pi > #pat then return si > #syls end
    if si > #syls then return false end
    if pat:sub(pi, pi) == "?" then return go(si + 1, pi + 1) end
    local sy = syls[si]
    if pat:sub(pi, pi + #sy - 1) == sy then return go(si + 1, pi + #sy) end
    return false
  end
  return go(1, 1)
end

function M.func(input, env)
  local inp = env.engine.context.input or ""
  if not inp:find("?", 1, true) then
    for cand in input:iter() do yield(cand) end
    return
  end
  for cand in input:iter() do
    local part = inp:sub(cand.start + 1, cand._end)
    if not part:find("?", 1, true) or fits(cand.comment, part) then yield(cand) end
  end
end

return M
