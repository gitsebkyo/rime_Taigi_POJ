-- taigi_poj_bpmf.lua
-- 注音反查 → POJ。掛法：engine/filters 裡的 lua_filter@*taigi_poj_bpmf
--
-- 打 ~ 再用銥注音（大千鍵盤）打華語，例如 ~2u04su3（ㄉㄧㄢˋㄋㄠˇ 電腦）。
-- reverse_lookup_translator 先用你的銥注音詞庫查出華語詞，這裡再用
-- taigi_poj 字典最後面的對照索引換成 POJ：候選文字是 POJ，華語漢字放在註解。
-- 漢字只用來「對照」，不是輸入碼。查不到台語寫法的華語詞不顯示；
-- 整頁都查不到時才把華語詞原樣列出，方便你知道字典裡沒有。

local U = require("taigi_poj_util")

local M = {}

function M.init(env)
  env.rdb = ReverseLookup("taigi_poj")
  env.option = "hanji_output"
end

function M.func(input, env)
  local seen = {}
  local misses = {}
  local hits = 0
  local hanji = env.engine.context:get_option(env.option) or false
  for cand in input:iter() do
    local found = env.rdb and env.rdb:lookup(cand.text) or ""
    if found ~= "" and hanji then
      -- 漢字模式：候選是漢字，註解列出 POJ 讀音
      local list = U.parse_list(found)
      if not seen[cand.text] then
        seen[cand.text] = true
        local c = Candidate("poj_bpmf", cand.start, cand._end, cand.text,
          "(" .. table.concat(list, "／", 1, math.min(#list, 3)) .. ")")
        c.quality = cand.quality
        c.preedit = cand.preedit
        yield(c)
        hits = hits + 1
      end
    elseif found ~= "" then
      for _, poj in ipairs(U.parse_list(found)) do
        local key = poj .. "\t" .. cand.text
        if not seen[key] then
          seen[key] = true
          local c = Candidate("poj_bpmf", cand.start, cand._end, poj, "(" .. cand.text .. ")")
          c.quality = cand.quality
          c.preedit = cand.preedit
          yield(c)
          hits = hits + 1
        end
      end
    elseif #misses < 20 then
      misses[#misses + 1] = cand
    end
  end
  if hits == 0 then
    for _, cand in ipairs(misses) do
      cand.comment = "（華語，無台語對照）"
      yield(cand)
    end
  end
end

-- 只處理 ~ 反查段落
function M.tags_match(seg, env)
  return seg:has_tag("reverse_lookup")
end

return M
