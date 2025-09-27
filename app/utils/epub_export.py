from ebooklib import epub

def render_epub(title: str, body_html: str) -> bytes:
    book = epub.EpubBook()
    book.set_identifier('id123456')
    book.set_title(title)
    book.add_author('AI Generator')

    chapter = epub.EpubHtml(title='Content', file_name='chap_01.xhtml', lang='en')
    chapter.content = body_html
    book.add_item(chapter)
    book.toc = (epub.Link('chap_01.xhtml', 'Content', 'chap_01'),)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    style = 'BODY { font-family: Arial; }'
    nav_css = epub.EpubItem(uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style)
    book.add_item(nav_css)

    epub.write_epub('temp.epub', book)
    with open('temp.epub','rb') as f:
        data = f.read()
    import os
    os.remove('temp.epub')
    return data
