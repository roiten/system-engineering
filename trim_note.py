from docx import Document
p = r"Lab4\Лабораторная работа № 4.1 Системная инженерия - отчет (Call2Summary).docx"
doc = Document(p)
new_text = "Открытые параметры: NFR-04 — окно 2048–4096 токенов при требовании 32 000 (DEF-001); порог DER не зафиксирован, до испытания принимается ориентир 25% для 2–3 говорящих. Для FR-08 и NFR-06 не согласованы предельное время генерации резюме и политика восстановления."
for para in doc.paragraphs:
    if para.text.strip().startswith("NFR-04 в ЛР 3.1 уже отмечено"):
        if para.runs:
            para.runs[0].text = new_text
            for r in para.runs[1:]:
                r.text = ''
        else:
            para.text = new_text
        print("note trimmed")
        break
doc.save(p)
