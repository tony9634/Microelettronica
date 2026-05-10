local function create_word_field(label, caption_text)
  return {
    pandoc.Str(label .. " "),
    pandoc.RawInline('openxml', '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> SEQ Figura \\* ARABIC </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>0</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'),
    pandoc.Str(": "),
    table.unpack(caption_text)
  }
end

function Figure(elem)
  local img_content = nil
  for _, block in ipairs(elem.content) do
    if block.t == "Plain" or block.t == "Para" then img_content = block.content break end
  end
  if not img_content then return elem end
  local caption_with_field = create_word_field("Figura", elem.caption.long[1].content)
  return {
    pandoc.Para(img_content),
    -- Applica lo stile 'Caption' che centreremo via Python
    pandoc.Para(caption_with_field, {style = "Caption"})
  }
end

function Math(el)
  local t = el.text
  -- Pulisce i comandi LaTeX che rompono Pandoc
  t = t:gsub("\\mathrlap%s*%b{}", ""):gsub("\\rule%s*%b{}%b{}", "")
  t = t:gsub("\\braket%s*{(.-)%s*|%s*(.-)}", "⟨%1|%2⟩")
  t = t:gsub("\\bra%s*{(.-)}", "⟨%1|"):gsub("\\ket%s*{(.-)}", "|%1⟩")
  return pandoc.Math(el.mathtype, t)
end