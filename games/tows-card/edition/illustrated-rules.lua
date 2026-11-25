-- SPDX-License-Identifier: MIT
-- Every programme uses the same four-column route matrix. Put each alternative
-- on its own line and mark closed routes without crossing out their requirements.
function Table(t)
  local head = t.head.rows[1]
  if not head then return end
  local first = pandoc.utils.stringify(head.cells[1].contents)
  if first == 'Name · ID' then
    -- The source table contains two alphabetical runs. Reassemble them before
    -- letting TeX balance each page into two consecutive reading columns.
    local lines = {[[\begin{multicols}{2}\raggedcolumns\small]]}
    for _, col in ipairs({1, 3}) do
      for _, row in ipairs(t.bodies[1].body) do
        local entry = row.cells[col].contents
        if pandoc.utils.stringify(entry) ~= '' then
          local name = pandoc.write(pandoc.Pandoc(entry), 'latex'):gsub('%s+$','')
          local page = pandoc.write(pandoc.Pandoc(row.cells[col+1].contents), 'latex'):gsub('%s+$','')
          table.insert(lines, [[\noindent\parbox[t]{\linewidth}{\raggedright ]] ..
            name .. [[\nobreak\enspace\dotfill\nobreak\enspace ]] .. page .. [[}\par]])
        end
      end
    end
    table.insert(lines,[[\end{multicols}]])
    return pandoc.RawBlock('latex',table.concat(lines,'\n'))
  end
  local widths = ({
    ['Programme (oldest first)'] = {.30, .07, .21, .17, .25},
    ['Call'] = {.32, .14, .54},
    ['Term'] = {.20, .63, .17},
  })[first]
  if widths and #widths == #t.colspecs then
    local specs = t.colspecs
    for i, width in ipairs(widths) do
      specs[i] = {specs[i][1], width}
    end
    t.colspecs = specs
    return t
  end
  if first ~= 'Dial' then return end
  local lines = {
    [[\par\noindent{\sffamily\normalsize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.22}]],
    [[\begin{tabularx}{\linewidth}{@{}lXXX@{}}\rowcolor{station}]],
    [[\leavevmode\color{white}Dial & \leavevmode\color{white}Approach & \leavevmode\color{white}Undertaking & \leavevmode\color{white}Securing \\]]
  }
  for _, body in ipairs(t.bodies) do
    for i, row in ipairs(body.body) do
      local cells = {}
      for _, cell in ipairs(row.cells) do
        local tex = pandoc.write(pandoc.Pandoc(cell.contents), 'latex'):gsub('%s+$','')
        tex = tex:gsub('★',[[\DeskStars{★}]]):gsub(' / ',[[ \newline ]])
        tex = tex:gsub([[\st{([AB]): ([^}]+)}]], [[%1†: %2]])
        table.insert(cells,tex)
      end
      table.insert(lines,(i % 2 == 1 and [[\rowcolor{mist}]] or '') ..
          table.concat(cells,' & ') .. [[ \\]])
    end
  end
  table.insert(lines,[[\end{tabularx}}\par]])
  return pandoc.RawBlock('latex',table.concat(lines,'\n'))
end
