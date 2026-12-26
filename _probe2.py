import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
i = src.find('id="q"')
print("search input at:", i)
print(repr(src[max(0,i-300):i+300]))