import fitz  # PyMuPDF
import re
from pathlib import Path

RAW_DIR = Path("data/documents/raw")
CLEAN_DIR = Path("data/documents/clean")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# Файлы, которые уже были (их не трогаем, чтобы не переделывать)
EXISTING = {
    "akadem_otpusk.pdf", "polozhenie_perevod.pdf", "polozhenie_povyshennaya_stipendiya.pdf",
    "polozhenie_stipendii.pdf", "polozhenie_tkipa.pdf", "pravila_obshchezhitie.pdf",
    "pravila_vnutrenniy_rasporyadok.pdf", "razmer_stipendii.pdf", "rezhim_zanyatiy.pdf",
    "ustav_magtu.pdf"
}

def clean_text(text):
    # Убираем лишние пробелы и переносы
    text = re.sub(r'\s+', ' ', text)
    # Восстанавливаем абзацы (примерно)
    text = text.replace('. ', '.\n')
    return text.strip()

for pdf_path in RAW_DIR.glob("*.pdf"):
    if pdf_path.name in EXISTING:
        continue
    
    print(f"Обработка: {pdf_path.name}")
    try:
        doc = fitz.open(pdf_path)
        full_text = ""
        for page in doc:
            full_text += page.get_text() + "\n"
        
        cleaned = clean_text(full_text)
        
        # Создаем имя для md файла (убираем pdf, заменяем спецсимволы)
        md_name = pdf_path.stem.lower().replace(" ", "_").replace("-", "_") + ".md"
        out_path = CLEAN_DIR / md_name
        
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(f"# {pdf_path.stem}\n\n{cleaned}")
        print(f"  -> Сохранено: {out_path}")
    except Exception as e:
        print(f"  [!] Ошибка: {e}")

print("\nГотово!")
