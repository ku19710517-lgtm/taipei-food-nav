import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
print("len:", len(src))
print("has card_html:", 'card_html' in src)
print("has data-cat:", 'data-cat' in src)
# find the article tag
i = src.find('<article')
print("article at:", i)
if i >= 0:
    print(repr(src[i:i+300]))