from io import BytesIO
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

writer = PdfWriter()
font = writer._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')}))
for text in ['First page','Second page']:
    page=writer.add_blank_page(300,300)
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
    stream=DecodedStreamObject()
    stream.set_data(f'BT /F1 12 Tf 10 250 Td ({text}) Tj ET'.encode('ascii'))
    page[NameObject('/Contents')]=writer._add_object(stream)
out=BytesIO()
writer.write(out)
Path(__file__).parent.joinpath('dds-pdf-extract/internal/pdf/testdata/text.pdf').write_bytes(out.getvalue())
