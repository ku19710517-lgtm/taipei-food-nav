import io, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
s = io.open(p, encoding='utf-8').read()
print('size KB      ', round(os.path.getsize(p) / 1024, 1))
print('cards        ', s.count('class="card"'))
print('dir links    ', s.count('/maps/dir/'))
print('search links ', s.count('/maps/search/'))
print('placeholders ', '{{' in s)
print('utf8 ok      ', '台北' in s and '雞白湯' in s and '青花驕' in s)
