import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
i = src.find('id="q"')
snippet = src[i-5:i+150]
print(repr(snippet))
# find the exact input tag
j = src.find('<input id="q"')
k = src.find('>', j)
print("EXACT:", repr(src[j:k+1]))