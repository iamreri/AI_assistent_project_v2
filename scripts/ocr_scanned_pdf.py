import pymupdf
import tempfile
import sys
from pathlib import Path
import Vision
import Quartz
from Foundation import NSURL


def ocr_image_to_text(image_path):
    url = NSURL.fileURLWithPath_(str(image_path))
    source = Quartz.CGImageSourceCreateWithURL(url, None)
    if source is None:
        return ""
    image = Quartz.CGImageSourceCreateImageAtIndex(source, 0, None)
    if image is None:
        return ""

    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLanguages_(["ru-RU", "en-US"])
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)

    handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(image, None)
    handler.performRequests_error_([request], None)

    results = request.results() or []
    lines = []
    for r in results:
        candidates = r.topCandidates_(1)
        if candidates and len(candidates) > 0:
            lines.append(str(candidates[0].string()))
    return "\n".join(lines)


def ocr_pdf_to_searchable_pdf(input_pdf, output_pdf):
    src = pymupdf.open(input_pdf)
    new_doc = pymupdf.open()
    print(f"Обработка: {input_pdf} ({len(src)} страниц)")
    with tempfile.TemporaryDirectory() as tmpdir:
        for i, page in enumerate(src):
            mat = pymupdf.Matrix(2, 2)  # 2x для лучшего распознавания
            pix = page.get_pixmap(matrix=mat)
            img_path = Path(tmpdir) / f"page_{i}.png"
            pix.save(str(img_path))
            text = ocr_image_to_text(img_path)
            print(f"  [стр {i+1}/{len(src)}] {len(text)} символов")
            new_page = new_doc.new_page(width=595, height=842)  # A4
            if text.strip():
                new_page.insert_textbox(
                    pymupdf.Rect(30, 30, 565, 812),
                    text,
                    fontsize=8,
                )
    new_doc.save(output_pdf)
    print(f"Сохранено: {output_pdf}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Использование: python scripts/ocr_scanned_pdf.py <input.pdf> <output.pdf>")
        sys.exit(1)
    ocr_pdf_to_searchable_pdf(sys.argv[1], sys.argv[2])
