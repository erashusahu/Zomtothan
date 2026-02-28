import sys
import zipfile
import xml.etree.ElementTree as ET

def read_docx(path):
    with zipfile.ZipFile(path) as docx:
        tree = ET.XML(docx.read('word/document.xml'))
        text = []
        for p in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
            t_nodes = p.findall('.//*{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')
            p_text = ''.join(node.text for node in t_nodes if node.text)
            if p_text: text.append(p_text)
        return '\n'.join(text)

if __name__ == '__main__':
    print(read_docx(sys.argv[1]))
