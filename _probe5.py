import io
src = io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py', encoding='utf-8').read()
j = src.find('<input id="q"')
k = src.find('>', j)
exact = src[j:k+1]
print("EXACT repr:", repr(exact))
# write it to a file for byte-exact comparison
io.open(r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\_exact_input.txt', 'w', encoding='utf-8').write(exact)