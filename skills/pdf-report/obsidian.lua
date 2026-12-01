-- obsidian.lua — traduce sintaxis Obsidian al HTML que brand.css espera.
-- Wikilinks -> texto, ![[img]] -> imagen real, callouts -> <div class="callout">.
-- Requiere: -f markdown+wikilinks_title_after_pipe+mark  (checkboxes y ==mark==
-- los resuelve pandoc solo: ☐ / ☒ y <span class="mark">).

local function note_dir()
  local f = PANDOC_STATE.input_files and PANDOC_STATE.input_files[1]
  if not f then return "." end
  return f:match("^(.*)/[^/]*$") or "."
end

local function file_exists(p)
  local h = io.open(p, "rb")
  if h then h:close(); return true end
  return false
end

-- [[Otra Nota]] / [[Nota|alias]] -> "Otra Nota" / "alias"
local function strip_wikilinks(inlines)
  return inlines:walk({
    Link = function(el)
      if el.target:match("^wikilink") or (el.title == "wikilink") then
        return el.content
      end
    end,
  })
end

-- ![[imagen.png]] llega como texto plano: intenta resolverla como imagen
local function resolve_embeds(inlines)
  local dir = note_dir()
  return inlines:walk({
    Str = function(el)
      local target = el.text:match("^!%[%[([^%]]+)%]%](.*)$")
      if not target then return nil end
      local name = target:match("^[^|]*/([^/|]+)$") or target:match("^([^|]+)$")
      for _, candidate in ipairs({
        dir .. "/" .. target,
        dir .. "/attachments/" .. name,
        dir .. "/../attachments/" .. name,
      }) do
        if file_exists(candidate) then
          return pandoc.Image({ pandoc.Str((""):sub(1, 0)) }, candidate)
        end
      end
      return pandoc.Str(name) -- sin archivo: deja el nombre, no rompe el PDF
    end,
  })
end

local CALLOUT_KINDS = {
  note = true, info = true, todo = true, abstract = true, summary = true,
  tldr = true, tip = true, hint = true, important = true, success = true,
  check = true, done = true, question = true, help = true, faq = true,
  warning = true, caution = true, attention = true, failure = true,
  fail = true, missing = true, danger = true, error = true, bug = true,
  example = true, quote = true, cite = true,
}

-- > [!warning] Título  +  cuerpo  ->  Div con clase
local function convert_callout(el)
  local first = el.content[1]
  if not first or first.t ~= "Para" and first.t ~= "Plain" then return nil end
  local head = first.content[1]
  if not head or head.t ~= "Str" then return nil end
  local kind = head.text:match("^%[!(%a+)%]$")
  if not kind then return nil end
  kind = kind:lower()
  if not CALLOUT_KINDS[kind] then return nil end

  -- título = resto de la primera línea; el resto del blockquote es el cuerpo
  local rest, body = pandoc.Inlines({}), {}
  local seen_break, pending_space = false, false
  for i, inline in ipairs(first.content) do
    if i == 1 then
      -- el propio "[!kind]" se descarta
    elseif inline.t == "SoftBreak" or inline.t == "LineBreak" then
      seen_break = true
      pending_space = true
    elseif not seen_break then
      if not (inline.t == "Space" and #rest == 0) then rest:insert(inline) end
    else
      if pending_space and inline.t ~= "Space" then
        body[#body + 1] = pandoc.Space()
      end
      pending_space = false
      body[#body + 1] = inline
    end
  end

  local blocks = {}
  if #body > 0 then blocks[#blocks + 1] = pandoc.Para(body) end
  for i = 2, #el.content do blocks[#blocks + 1] = el.content[i] end

  if #rest > 0 or true then
    local label = pandoc.Div({ pandoc.Plain(rest) }, { class = "callout-title" })
    table.insert(blocks, 1, label)
  end
  return pandoc.Div(blocks, { class = "callout callout-" .. kind })
end

-- Marca las listas de tareas para que la CSS quite la viñeta
local function mark_tasks(el)
  if el.t ~= "BulletList" then return nil end
  local all_tasks = true
  for _, item in ipairs(el.content) do
    local head = item[1] and item[1].content and item[1].content[1]
    local is_task = head and head.t == "Str" and (head.text == "☐" or head.text == "☒")
    if not is_task then all_tasks = false break end
  end
  if all_tasks then
    -- pandoc 3.1 no permite atributos en BulletList: lo envuelvo
    return pandoc.Div({ pandoc.BulletList(el.content) }, { class = "task-list" })
  end
end

-- ☐ / ☒ -> Span que dibuja la CSS (look de marca, sin depender de fuentes)
local function checkbox(inlines)
  return inlines:walk({
    Str = function(el)
      if el.text == "☐" then
        return pandoc.Span({ pandoc.Str("") }, { class = "checkbox" })
      elseif el.text == "☒" then
        return pandoc.Span({ pandoc.Str("") }, { class = "checkbox checked" })
      end
    end,
  })
end

function Pandoc(doc)
  doc.blocks = doc.blocks:walk({
    BlockQuote = convert_callout,
    BulletList = mark_tasks,
  })
  doc.blocks = doc.blocks:walk({
    Para = function(el)
      el.content = checkbox(strip_wikilinks(el.content))
      el.content = resolve_embeds(el.content)
      return el
    end,
    Plain = function(el)
      el.content = checkbox(strip_wikilinks(el.content))
      el.content = resolve_embeds(el.content)
      return el
    end,
    Header = function(el)
      el.content = strip_wikilinks(el.content)
      el.content = resolve_embeds(el.content)
      return el
    end,
    Table = function(el)
      -- Tablas cortas no se parten entre páginas; las largas sí (con
      -- cabecera repetida), para no dejar medias páginas en blanco.
      local rows = 0
      for _, body in ipairs(el.bodies) do rows = rows + #body.body end
      if rows <= 10 then el.attr.classes:insert("keep") end
      return el:walk({
        Plain = function(p)
          p.content = strip_wikilinks(p.content)
          return p
        end,
      })
    end,
  })
  return doc
end
