import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
i = src.find('data-cat=')
print(repr(src[i-100:i+200]))