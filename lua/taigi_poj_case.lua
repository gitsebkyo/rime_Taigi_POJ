-- taigi_poj_case.lua：大小寫切換（原本在 rime.lua 的 poj_case_filter，3.3 搬進 lua/ 資料夾）
-- 掛法：engine/filters 裡的 lua_filter@*taigi_poj_case（放最後）
-- Ctrl+Shift+Z：首字大寫（poj_cap）；Ctrl+Shift+X：全大寫（poj_upper）；打大寫字母開頭也會自動首字大寫。
-- 內容跟你 2026-12-03 修好的 rime.lua 相同，包括「游標移到句中時，前段候選原樣放行」。

local poj_map = {
    ["ā"]="Ā", ["ē"]="Ē", ["ī"]="Ī", ["ō"]="Ō", ["ū"]="Ū",
    ["á"]="Á", ["é"]="É", ["í"]="Í", ["ó"]="Ó", ["ú"]="Ú", ["ḿ"]="Ḿ", ["ń"]="Ń",
    ["à"]="À", ["è"]="È", ["ì"]="Ì", ["ò"]="Ò", ["ù"]="Ù",
    ["â"]="Â", ["ê"]="Ê", ["î"]="Î", ["ô"]="Ô", ["û"]="Û",
    ["a̍"]="A̍", ["e̍"]="E̍", ["i̍"]="I̍", ["o̍"]="O̍", ["u̍"]="U̍"
}

local function filter(input, env)
    local is_cap = env.engine.context:get_option("poj_cap")
    local is_upper = env.engine.context:get_option("poj_upper")
    local raw_input = env.engine.context.input or ""
    local auto_cap = raw_input:match("^[A-Z]") ~= nil

    for cand in input:iter() do
        if cand._end == #raw_input then
            if not is_cap and not is_upper and not auto_cap then
                yield(cand)
            else
                local text = cand.text
                local new_text = ""
                local i = 1
                for c in text:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
                    if is_upper or ((is_cap or auto_cap) and i == 1) then
                        local upper = poj_map[c]
                        if not upper and c:match("^[a-z]$") then
                            upper = c:upper()
                        end
                        new_text = new_text .. (upper or c)
                    else
                        new_text = new_text .. c
                    end
                    i = i + 1
                end
                yield(Candidate(cand.type, cand.start, cand._end, new_text, cand.comment))
            end
        else
            -- 游標移到句中時的前段候選：原樣放行
            yield(cand)
        end
    end
end

return filter
